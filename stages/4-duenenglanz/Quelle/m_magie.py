"""Hallensäule, Sonnenportal, rotes Portal, Ankunft, Sonnenkreis, Einsturzboden, Sonnentor, Zwischenwand und die Bodenzeichen."""
from wueste import *
from m_tempel import fahne
G = 'Pyramide und Tempel'; GM = 'Magie und Mechanik'
ZEI = ('sonne', 'ankh', 'auge', 'feder', 'skarab', 'was', 'stern', 'falke', 'djed', 'kobra', 'berg', 'schilf2')
GLUT, GLUT2 = '#ff5a1c', '#ffb040'


def ring(r0, r1, y0, y1, n, stoff, c, g=0.0, hart=30, fase=0.25):
    """Liegender Ring mit rechteckigem Querschnitt und leichter Fase, Oberseite y1."""
    f = min(y1 - y0, r1 - r0) * fase; return dreh([(r1, y0), (r1, y1 - f), (r1 - f, y1), (r0 + f, y1), (r0, y1 - f), (r0, y0)] if S.art == 'voll' else [(r1, y0), (r1, y1), (r0, y1), (r0, y0)], n / max(S.q, 1e-6), stoff, c, g, hart=hart, laengs=False, hohl=False)
def strudel(r, n, farben, mat, arme=4, hub=0.0, dreh_=1.6, seed=1, breit=0.13):
    """Spiralarme in der xz-Ebene, nach innen auslaufend."""
    m = M(); k = je(voll=34, pc=16, q=9, pcf=6, qf=5)
    for i in range(arme):
        t = np.linspace(0, 1, k); w = i * TAU / arme + t * dreh_ * TAU / 2; q = r * (1 - .94 * t); b = r * breit * np.sin(np.pi * np.clip(t * 1.05, 0, 1)) ** .6 * (1 - .55 * t); P = np.stack([np.stack([np.sin(w) * (q + s * b), hub * t + 0 * w + (.05 * r * (1 - abs(s)) if s == 0 else 0) * (1 - t), np.cos(w) * (q + s * b)], 1) for s in (-1, 0, 1)], 1); m = m + _netz(P, 'weiss', farben[i % len(farben)], 0, np.repeat((1.15 - .45 * t)[:, None], 3, 1), 1., (0, 1, 0)).stoff(mat)
    return m
from wueste import _netz


@modell('Hallensaeule', 'Hallensäule', G, 'SG_Hallensaeule', stufen=2, ao=0.35, note='16,7 m hohe Papyrussäule der Halle: Bündelschaft, drei Schriftbänder, Relieffiguren, Kelchkapitell; das Skarabäus-Juwel glimmt')
def hallensaeule(a):
    a += saeule(16.67, 1.28, 1, 'papyrus', n=64, stiele=12)
    if nah():
        for y, k in ((3.2, LAPIS), (6.6, KARNEOL)):
            r = 1.30 if y < 5 else 1.25; a += friesring(r, y, .62, 'gold', int(je(voll=64, pc=24, q=10)), r * .99) + sum((dreh([(r, y + s * .36 - .05), (r + .05, y + s * .36), (r, y + s * .36 + .05)], seg(64, 24, 10), 'metall', GOLD, 1., laengs=False) for s in (-1, 1)), M())
        for i in range(je(voll=6, pc=6, q=0)): a += figur(('falke', 'mensch', 'schakal')[i % 3], 2.0, .05, ('sonne', 'federn', 'weiss')[i % 3], stab=i % 3 != 1).t(-.1, 0, 0).r(-.6, 0, 0).t(0, 3.95, 1.235).r(0, i * 60 + 30, 0)
    a += (skarabaeus(1.0, LAPIS, GOLD) + fluegel(1.15, .55, .05, 2, 7).t(.24, .0, .04) + fluegel(1.15, .55, .05, 2, 7).t(.24, 0, .04).sx()).t(0, 10.55, 1.13) if S.art in ('voll', 'pc') else skarabaeus(1.0, LAPIS, GOLD, False).t(0, 10.55, 1.13) if nah() else M()
    a.teil(edelstein(.30, '#ffb040', n=10, mat='sonne').t(0, 11.35, 1.10), (0, 11.35, 1.2), pulst(.12, 3)); a += wehenkreis(1.72, .55, .30, 5)


@modell('Portal', 'Sonnenportal', GM, 'SG_Portal', stufen=2, ao=0.4, misch=1.0, note='Zwei Papyrussäulen unter bemaltem Sturz, Flügelsonne, Strahlenring und drehender Sandwirbel; erscheint nach dem Sieg')
def portal(a):
    a += block(5.2, .22, 1.44, 1, OCKER, .025, 6, ohne='-y').t(0, .11, 0) + block(4.7, .18, 1.16, 2, HELLS, .02, 4, ohne='-y').t(0, .31, 0) + (fries(4.6, .14, 'gold').t(0, .31, .588) if nah() else M())
    for s in (-1, 1): a += saeule(4.05, .36, 3 + s, 'papyrus', n=32).t(s * 2.05, .40, 0)
    a += block(5.0, .40, .86, 5, LAPIS, .02, 0, 'email', g=.3, lf=True).t(0, 4.64, 0) + (inschrift(4.7, .28, 6, 14, GOLD, LAPIS, .012, gold=True) if S.art in ('voll', 'pc') else fries(4.7, .28, 'gold')).t(0, 4.64, .448) + kranz(5.0, .86, .36, .10).t(0, 4.83, 0)
    fe, so, fl, fr = fluegelsonne(3.4, .80, .08); a += (fe + fl + fr + so).t(0, 4.62, .50)
    n = je(voll=24, pc=24, q=12, pcf=8, qf=8); r = dreh([(1.42, -.10), (1.66, -.10), (1.72, 0), (1.66, .10), (1.42, .10), (1.36, 0), (1.42, -.10)], seg(72, 32, 16), 'metall', GOLD, 1., hart=30, laengs=False, hohl=False).r(90, 0, 0) + sum((platte(np.array([(-.07, 1.68), (.07, 1.68), (0, 1.98 if i % 2 else 1.84)]), .06, .012 if S.art == 'voll' else 0, 'metall', GOLD, 1.).t(0, 0, -.03).r(0, 0, i * 360 / n) for i in range(n)), M())
    if nah(): r = r + sum((zeichen(q, .19, .015, LAPIS, 'email', .3).t(0, 1.445, .10).r(0, 0, -i * 30) for i, q in enumerate(ZEI)), M())
    a.teil(r.t(0, 2.32, 0), (0, 2.32, 0), dreht(.5, (0, 0, 1))); w = strudel(1.40, 0, ['#ffc860', '#ffe8a8', '#ff9a30', '#ffd888'], 'sonne', 6, .18, 1.5) + dreh([(0, -.03), (1.40, -.03)], seg(40, 18, 10), 'weiss', '#c87820').stoff('sonne'); a.teil(w.r(90, 0, 0).t(0, 2.32, 0), (0, 2.32, 0), dreht(-2, (0, 0, 1))); w2 = strudel(1.0, 0, ['#fff4c8', '#ffd070'], 'licht', 3, .16, 1.2, breit=.08); a.teil(w2.r(90, 0, 0).t(0, 2.32, .10), (0, 2.32, .1), dreht(-4, (0, 0, 1)))
    if nah():
        for i in range(4): p = (np.sin(i * 1.7) * .9, 1.6 + .4 * i, .22); a.teil(sum((kristall(.018, .05, 4, 'sonne', '#ffe0a0').t(p[0] + .1 * j, p[1] + .13 * j, p[2]) for j in range(3)), M()), p, Motion('funken', bob=1.0, bob_c=5, smax=1., ph=i / 4))
    a += wehenring(2.6, .72, .3, .18, 8)


@modell('Hoellenportal', 'Rotes Portal', GM, 'SG_Hoellenportal', stufen=2, ao=0.3, note='Liegt am Grund des Schachts: Basaltkranz mit Dornen, glühender Runenring, dreifacher Strudel, steigende Glut')
def hoellenportal(a):
    B = '#4a3440'; g = rng(3)
    for k in range(16 if nah() else 9): w = k * TAU / (16 if nah() else 9); s = g.uniform(.55, .80) * (1 if nah() else 1.4); a += brocken_(s, 10 + k, [B, '#5a3c40', '#3c2c3c'][k % 3], .55).t(np.sin(w) * 3.72, .10, np.cos(w) * 3.72)
    for k in range(12 if nah() else 0): w = (k + .5) * TAU / 12; q = kristall(.16, g.uniform(.6, .95), 6, 'atlas', '#3a2630') if S.art != 'voll' else dreh(spline([(0, 0), (.17, .02), (.13, .30), (.05, .66), (0, .84)], 4), 9, 'stein', '#3a2630', hart=25); a += q.r(-28, 0, 0).t(0, .20, 3.62).r(0, np.degrees(w), 0)
    a += ring(3.02, 3.46, -.05, .26, seg(80, 36, 18), 'stein', '#5c3a3c') + ring(2.98, 3.06, .10, .30, seg(80, 36, 18), 'metall', '#b06030', 1.)
    if nah(): a.teil(sum((zeichen(q, .30, .02, GLUT2, 'weiss', 0).r(-90, 0, 0).t(0, .265, 3.40).r(0, i * 30, 0) for i, q in enumerate(ZEI)), M()).stoff('gluehen'), (0, .27, 0), Motion('schimmern', smin=1., smax=1.))
    a += dreh([(0, -.06), (3.05, -.06)], seg(56, 28, 14), 'weiss', '#7a140a').stoff('gluehen')
    a.teil(strudel(2.95, 0, [GLUT, '#ff8a28', '#e83a10', '#ff6a20'], 'gluehen', 8, .10, 1.4, breit=.12), (0, 0, 0), dreht(-2)); a.teil(strudel(2.1, 0, [GLUT2, '#ffd888'], 'flamme', 4, .16, 1.3, breit=.09).t(0, .06, 0), (0, .06, 0), dreht(-3)); a.teil(dreh(spline([(0, .34), (.20, .26), (.55, .10), (.80, .02)], je(voll=4, pc=2, q=1)), seg(32, 14, 8), 'weiss', '#ffe8b0').stoff('flamme'), (0, .1, 0), pulst(.10, 6))
    for i in range(6 if nah() else 2): w = i * 1.05; p = (np.cos(w) * (1.0 + .3 * (i % 3)), .3, np.sin(w) * (1.0 + .3 * (i % 3))); a.teil(sum((kristall(.05, .13, 4, 'gluehen', GLUT2).t(p[0] + .22 * np.sin(j * 2.3), p[1] + .15 * j, p[2] + .22 * np.cos(j * 2.3)) for j in range(je(voll=5, pc=3, q=2))), M()), p, Motion('funken', bob=2.0, bob_c=6, smax=1., ph=i / 6))


@modell('Ankunft', 'Glühender Durchgang', 'Höhle', 'SG_Ankunft', stufen=2, ao=0.4, note='Felsdurchgang aus der Mine: geschichtete Pfeiler und Sturz, Glutadern in den Rissen, Glutschleier in der Öffnung (3 × 4 m)')
def ankunft(a):
    c = ['#6a4438', '#7a5040', '#5a3a34']
    def fels(h, seed, farbe=0, schief=.25):   # in der Vollfassung mit der Netzdichte der PC-Fassung, dafür mehr Bruchflächen
        art = S.art; S.art = 'pc' if art == 'voll' else art; n = {'voll': 18, 'pc': 11}.get(art, 8)
        try: return klotz(h, seed, n, c[farbe % 3], '#9a6a50', stoff='stein', schief=schief, bahn=je(voll=1.0, pc=1.6, q=2.5))
        finally: S.art = art
    for s in (-1, 1):
        for i, (x, y, z, hx, hy, hz) in enumerate(((2.55, .95, .05, 1.05, 1.15, 1.10), (2.60, 2.75, -.05, .95, 1.10, 1.0), (2.75, 4.10, -.10, .95, .80, 1.0), (3.65, .6, -.5, .75, .85, .9))): a += fels((hx, hy, hz), 20 + i + (s > 0) * 7, i).t(s * x, y, z)
    for i, (x, y, z, hx, hy, hz) in enumerate(((-1.2, 4.75, -.15, 1.5, .75, 1.15), (1.3, 4.85, -.2, 1.55, .72, 1.1), (0, 5.15, -.6, 2.0, .55, 1.2), (0, 2.2, -2.0, 2.9, 2.6, .6))): a += fels((hx, hy, hz), 40 + i, i + 1).t(x, y, z)
    if nah():
        for i in range(je(voll=9, pc=9, q=5)): x = -1.45 + 2.9 * i / je(voll=8, pc=8, q=4); l = .35 + .3 * np.sin(i * 2.3) ** 2; a += dreh(spline([(0, -l), (.05, -l * .7), (.13, -l * .2), (.18, .05)], je(voll=4, pc=2, q=1)), seg(12, 7, 5), 'stein', c[i % 3], hart=60).t(x, 4.18, .45 + .15 * np.cos(i * 3))
        a += sum((brocken_(.20 + .12 * (i % 3), 60 + i, c[i % 3]).t((1 if i % 2 else -1) * (1.9 + .35 * i), .12, 1.05 + .2 * (i % 3)) for i in range(6)), M()); a += wehe(1.7, .7, .30, 62).t(-2.6, -.03, 1.1) + wehe(1.4, .6, .24, 63).t(2.7, -.03, 1.15)
    ad = M(); g = rng(8)   # Glutadern
    for s in (-1, 1):
        for j in range(je(voll=5, pc=4, q=2)): y = .4 + .85 * j; x = s * g.uniform(1.75, 2.3); P = [(x, y, 1.05)]; [P.append((P[-1][0] + s * g.uniform(-.1, .35), P[-1][1] + g.uniform(.15, .40), P[-1][2] + g.uniform(-.08, .05))) for _ in range(4)]; ad = ad + rohr(P, lambda t: .055 * (1 - .8 * t), seg(6, 4, 3), 'weiss', GLUT)
    gl = _netz(np.array([[(x, y, -.55 + .12 * np.sin(x * 2 + y * 1.5)) for x in np.linspace(-1.75, 1.75, je(voll=13, pc=7, q=4))] for y in np.linspace(-.05, 4.3, je(voll=15, pc=8, q=5))]), 'weiss', '#e8481a', 0); gl.C = gl.C * (1.25 - .5 * np.clip(np.abs(gl.P[:, :1]) / 1.75, 0, 1) - .12 * gl.P[:, 1:2]); a.teil(ad.stoff('gluehen') + gl.stoff('gluehen'), (0, 2., 0), Motion('schimmern', smin=.98, smax=1.02, s_c=4))
    for q in range(2 if nah() else 0):   # Glutschleier: wehende Lichtbahnen vor der Öffnung, zwei Lagen gegeneinander
        b = M(); k = je(voll=26, pc=14, q=8)
        for j in range(je(voll=5, pc=4, q=3)): t = np.linspace(0, 1, k); x0 = -1.45 + 2.9 * (j + .5 * q + .2) / je(voll=5, pc=4, q=3); x = np.clip(x0 + .16 * np.sin(t * 5.2 + j * 1.9 + q) + .07 * np.sin(t * 11 + j), -1.62, 1.62); w = (.05 + .05 * ((j * 7 + q) % 3)) * np.sin(np.pi * np.clip(t * .96 + .03, 0, 1)) ** .7; b = b + _netz(np.stack([np.stack([x + e * w, .02 + 4.1 * t * (.82 + .06 * ((j + q) % 4)), -.34 + .10 * q + .05 * np.sin(t * 7 + j) + (0.02 if e == 0 else 0)], 1) for e in (-1, 0, 1)], 1), 'weiss', ['#ffb040', '#ffe08a'][q], 0, None, 1., (0, 0, 1)).stoff(['gluehen', 'flamme'][q])
        a.teil(b, (0, 0, -.35), Motion('schimmern', smin=.96, smax=1.04, s_c=3 + 2 * q))
    for i in range(3 if nah() else 0):
        x = -1.0 + i; z = zunge(1.5, .30, 70 + i, '#ffd070', '#ff4a10') + zunge(.95, .20, 80 + i, '#ffc058', '#f03c0c').t(.38, 0, .10) + (zunge(.70, .15, 90 + i, '#ffe090', '#ff5a18').t(-.34, 0, .16) + zunge(.42, .10, 95 + i, '#fff0b0', '#ff7a28').t(.14, 0, .24) if S.art != 'q' else M()); a.teil(z.t(x, 0, -.35), (x, 0, -.35), flackert(.14, 20, ph=i / 3)); a.teil(sum((kristall(.03, .08, 4, 'gluehen', GLUT2).t(-1 + i + .15 * j, .4 + .2 * j, -.2) for j in range(3)), M()), (-1. + i, .5, -.2), Motion('funken', bob=1.6, bob_c=6, smax=1., ph=i / 3))


@modell('Sonnenkreis', 'Sonnenkreis', GM, 'SG_Sonnenkreis', stufen=2, ao=0.25, note='Bodenmosaik, 5 m: Strahlenkranz aus Fayence und Gold, zwei gegenläufig drehende Zeichenringe, glimmendes Sonnenherz')
def sonnenkreis(a):
    n = seg(80, 32, 16); a += dreh([(2.59, -.03), (2.57, .022), (0, .022)][::-1], n, 'stein', OCKER, laengs=False)
    a += ring(2.40, 2.57, 0, .072, n, 'metall', GOLD, 1.) + (ring(1.60, 1.68, 0, .055, n, 'metall', GOLD, 1.) + ring(.92, 1.0, 0, .055, n, 'metall', GOLD, 1.) if not fern() else M())
    z = je(voll=36, pc=36, q=18, pcf=0)
    for i in range(z or 0): c = [LAPIS, TUERKIS, KARNEOL][i % 3]; w = TAU / z; a += lochplatte(np.array([(-np.sin(w / 2) * 1.70, 1.70), (np.sin(w / 2) * 1.70, 1.70), (0, 2.36)]), [], 0, 'email', c, g=.3).r(-90, 0, 0).r(0, 180 + np.degrees(i * w), 0).t(0, .034, 0)
    if S.art == 'voll': a += sum((lochplatte(np.array([(-.10, 1.02), (.10, 1.02), (.06, 1.56), (-.06, 1.56)]), [], 0, 'email', [CREME_, LAPIS][i % 2], g=.2).r(-90, 0, 0).r(0, i * 15, 0).t(0, .033, 0) for i in range(24)), M())
    r1 = ring(2.02, 2.08, .036, .062, n, 'weiss', '#ffc050').stoff('sonne') + sum((zeichen(q, .30, .014, '#ffd070', 'weiss', 0).stoff('sonne').r(-90, 0, 0).t(0, .05, 1.98).r(0, i * 360 / je(voll=12, pc=12, q=8, pcf=6, qf=4), 0) for i, q in enumerate(ZEI[:je(voll=12, pc=12, q=8, pcf=6, qf=4)])), M()); a.teil(r1, (0, .05, 0), dreht(1))
    s8 = lochplatte(stern2d(8, .86, .44), [], .0, 'metall', GOLD, g=1.) if S.art != 'voll' else platte(stern2d(8, .86, .44), .02, .006, 'metall', GOLD, 1., unten=False); r2 = s8.r(-90, 0, 0).t(0, .060, 0) + dreh(spline([(.34, .055), (.24, .085), (0, .095)][::-1], je(voll=3, pc=1, q=1)), seg(28, 14, 8), 'weiss', '#ffb840').stoff('sonne'); r2 = r2 + sum((lochplatte(np.array([(-.03, .84), (.03, .84), (0, 1.20)]), [], 0, 'metall', GOLD, g=1.).r(-90, 0, 0).t(0, .060, 0).r(0, i * 45 + 22.5, 0) for i in range(8)), M()); a.teil(r2, (0, .06, 0), dreht(-2))


@modell('Einsturzboden', 'Einsturzboden', GM, 'SG_Einsturzboden', stufen=0, ao=0.3, note='Runde Platte über dem Schacht der Halle, r 4,6: zwölf Keile und Mittelstück als eigene Teile (fallen einzeln), Glut in den Fugen')
def einsturzboden(a):
    a += ring(4.42, 4.66, -.10, .035, seg(72, 36, 20), 'weiss', '#ff4a18').stoff('gluehen'); d = .26
    for k in range(12):
        a0, a1 = k * TAU / 12, (k + 1) * TAU / 12; am = (a0 + a1) / 2; f = .035; t = np.linspace(a0 + f / 4.5, a1 - f / 4.5, je(voll=9, pc=5, q=3)); ti = np.linspace(a1 - f / 1.6, a0 + f / 1.6, je(voll=4, pc=2, q=2)); P = np.vstack([np.c_[np.cos(t) * 4.48, -np.sin(t) * 4.48], np.c_[np.cos(ti) * 1.62, -np.sin(ti) * 1.62]]); P = P if _fl(P) > 0 else P[::-1]
        m = platte(P, d, .025 if S.art == 'voll' else 0, 'stein', [HELLS, OCKER][k % 2]).r(-90, 0, 0).t(0, -.20, 0); mx, mz = np.cos(am), np.sin(am); y = .062
        m = m + _bogen(4.10, 4.24, am, .23, y, 'metall', GOLD, 1.) + _bogen(1.80, 1.92, am, .20, y, 'metall', GOLD, 1.); m = m + (_bogen(1.98, 2.20, am, .20, y - .002, 'email', [LAPIS, KARNEOL][k % 2], .3) + _bogen(3.84, 4.05, am, .225, y - .002, 'email', TUERKIS, .3) if nah() else M())
        m = m + zeichen(ZEI[k], 1.15, .030, LAPIS if k % 2 == 0 else '#a04028', 'email', .3, mitte=True).r(-90, 0, 0).r(0, 90 - np.degrees(am), 0).r(0, 0, 0).t(mx * 3.02, y - .012, mz * 3.02)
        a.teil(m, (np.cos(am) * 2.5, 0, np.sin(am) * 2.5), Motion('starr', osc=.6, osc_c=6, axis=(np.sin(am), 0, -np.cos(am)), ph=(k * .37) % 1))
    c = dreh([(1.58, -.20), (1.58, .055), (1.54, .075), (0, .075)], seg(48, 24, 12), 'stein', HELLS, hart=30, laengs=False) + ring(1.30, 1.44, .06, .105, seg(48, 24, 12), 'metall', GOLD, 1.) + skarabaeus(1.75, LAPIS, GOLD).r(-90, 0, 0).t(0, .07, 0); a.teil(c, (0, .05, 0), pulst(.02, 4))
def _bogen(r0, r1, m, b, y, st, c, g): w = np.linspace(m - b, m + b, je(voll=9, pc=5, q=3)); return _netz(np.array([[(np.cos(x) * r, y, np.sin(x) * r) for x in w] for r in (r0, r1)]), st, c, g, None, .15, (0, 1, 0))
from wueste import _fl


def tor_auf(q):
    p = next(t for t in q.teile if t.get('name') == 'DG_Sonnentor_Platte'); t = np.linspace(0, 2.86, 87); k = np.clip((t - .30) / 2.44, 0, 1); y = -5.6 * (.35 * k + .65 * k * k * (3 - 2 * k)); r = .012 * np.sin(t * 61) * np.clip(t * 8, 0, 1) * np.clip((2.86 - t) * 5, 0, 1); return [(p['_k'], 'translation', t, np.stack([r, y, 0 * t], 1) + p['pivot'])]


@modell('Sonnentor', 'Sonnentor', G, 'SZ_Sonnentor', stufen=0, ao=0.35, note='Torplatte der großen Pyramide (Clip „Open“ senkt sie 5,6 m ab): Lapis mit Goldrahmen, Horusauge im Strahlenrad, Wächterfiguren, Schriftbänder')
def sonnentor(a):
    k = M() + block(4.70, 5.40, .70, 1, LAPIS, .03, 0, 'email', g=.3, lf=True, bahn=.6).t(0, 2.70, -.05)
    for y, h, s in ((5.02, .52, 2), (.40, .52, 3)): k = k + (inschrift(4.2, h, s, 9, GOLD, '#1a2c70', .018, gold=True) if S.art != 'q' else fries(4.2, h, 'gold')).t(0, y, .325) + sum((zier(4.6, .07, .07, GOLD).t(0, y + q * (h / 2 + .04), .30) for q in (-1, 1)), M())
    for s in (-1, 1): k = k + zier(3.95, .09, .07, GOLD).r(0, 0, 90).t(s * 2.24, 2.71, .30) + zier(3.95, .05, .06, GOLD).r(0, 0, 90).t(s * 1.60, 2.71, .30)
    k = k + sum((zeichen(q, .52, .035, [GOLD, TUERKIS, KARNEOL, GOLD, TUERKIS][i], 'metall' if i % 3 == 0 else 'email', 1. if i % 3 == 0 else .3).t(s * 1.92, .92 + i * .75, .30) for s in (-1, 1) for i, q in enumerate(('djed', 'ankh', 'sonne', 'feder', 'skarab'))), M())
    n = je(voll=24, pc=24, q=12); k = k + (dreh([(1.12, 0), (1.34, 0), (1.34, .12), (1.24, .17), (1.12, .12)], seg(72, 32, 16), 'metall', GOLD, 1., hart=30, laengs=False, hohl=False).r(90, 0, 0) + dreh([(0, .03), (1.14, .03)], seg(48, 24, 12), 'email', TUERKIS, .3, laengs=False).r(90, 0, 0) + sum((platte(np.array([(-.075, 1.30), (.075, 1.30), (0, 1.66 if i % 2 else 1.50)]), .08, .015 if S.art == 'voll' else 0, 'metall', GOLD, 1.).r(0, 0, i * 360 / n) for i in range(n)), M())).t(0, 2.70, .30)
    k = k + zeichen('auge', 1.75, .10, GOLD).t(0, 1.78, .33) + edelstein(.135, KARNEOL, n=10).t(-.02, 2.75, .42); fe, so, fl, fr = fluegelsonne(3.0, .52, .05, schlangen=False); k = k + (fe + so + fl + fr).t(0, 4.42, .31)
    a.teil(k, (0, 0, 0), None, name='DG_Sonnentor_Platte'); a += wehe(1.5, .34, .12, 71).t(-1.5, -.02, .42) + wehe(1.1, .28, .09, 72).t(1.6, -.02, .42); a.clips.append(('Open', tor_auf))


@modell('Zwischenwand', 'Zwischenwand der Gruft', G, 'SZ_Zwischenwand', stufen=2, ao=0.35, note='Quaderwand mit Schriftband und Sockelborte, von beiden Seiten gearbeitet')
def zwischenwand(a):
    for f in (0, 180): m = quaderwand(5.98, 2.52, 5, 1.0, 10 + f, [ST, OCKER, HELLS, '#d29858'], .10, .016, cm=ST, fein=.35).t(0, 0, .22) + inschrift(5.8, .34, 12 + f, None, HELLS, LAPIS, .018).t(0, 2.72, .27) + fries(5.8, .20, 'borte').t(0, .22, .245) + (sum((zier(5.9, .045, .05, GOLD).t(0, y, .24) for y in (2.52, 2.92, .10, .34)), M()) if nah() else M()); a += m.r(0, f, 0)
    a += block(6.0, .14, .60, 14, HELLS, .02, 6).t(0, 2.925, 0) + sum((block(.02, 2.9, .46, 15, ST, 0, 0).t(s * 2.985, 1.45, 0) for s in (-1, 1)), M())


@modell('Warnkreis', 'Warnkreis', GM, stufen=0, ao=0.0, kit='kit', note='Bodenzeichen vor Flächenangriffen, Radius 1: gezackter Ring mit Zeichen, im Spiel skaliert')
def warnkreis(a):
    n = je(voll=96, pc=48, q=28); m = ring(.93, 1.0, 0, .012, n, 'weiss', '#ffffff', fase=.2) + ring(.80, .815, 0, .008, n, 'weiss', '#ffffff'); k = je(voll=24, pc=24, q=16); m = m + sum((lochplatte(np.array([(-.035, .925), (.035, .925), (0, .845)])[::-1], [], 0, 'weiss', '#ffffff').r(-90, 0, 0).t(0, .006, 0).r(0, i * 360 / k, 0) for i in range(k)), M())
    if nah(): m = m + sum((zeichen(q, .10, .004, '#ffffff', 'weiss', 0).r(-90, 0, 0).t(0, .002, .78).r(0, i * 30, 0) for i, q in enumerate(ZEI)), M())
    a += m.stoff('licht')

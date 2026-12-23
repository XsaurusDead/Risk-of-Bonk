"""Die 23 Anhänger am Stabgriff: gleiche Technik wie die Stäbe, hängen vom Ursprung nach -y. Knochen „Figur“ schwingt im Spiel mit."""
from stabteile import *
from s_holz import aus, ri, kralle
from s_elemente import y3, s3, flocke
FY = -.20   # hier beginnt die Figur


def anhang(name, titel, farbe, band='#8a5a34', metall=GO, note=''):
    """Dekorator: Öse, geschlagenes Band mit Perle und Ring; danach baut fn(a, k) die Figur an den Knochen „Figur“."""
    def d(fn):
        @stab('A_' + name, titel, farbe, art='Anhänger', note=note)
        def _(a):
            a.nur = ['Idle']; a += me(torus(.030, .0085, 36, 10, stoff='metall', c=metall).r(90, 0, 0), metall)
            y = np.linspace(-.026, FY + .020, je(voll=40, pc=26, q=9))
            for s in range(2): f = (y - y[0]) * 78 + s * np.pi; a += rohr(np.stack([np.cos(f) * .0075, y, np.sin(f) * .0075], 1), .0088, je(voll=8, pc=6, q=4) / S.q, 'seil', band)
            a += me(ringe(-.036, .012, .005, .010, metall) + ringe(FY + .022, .012, .005, .012, metall), metall) + brillant(.015, 8, (misch(farbe, '#000000', .45), farbe) if False else (farbe, '#ffffff'), 2).t(0, -.108, 0) + me(ringe(-.097, .013, .004, .005, metall) + ringe(-.119, .013, .004, .005, metall), metall)
            k = a.kn('Figur', (0, FY + .012, 0)); a.teil(me(torus(.015, .0050, 24, 8, stoff='metall', c=metall).r(90, 0, 0).t(0, FY, 0), metall), k); fn(a, k)
        return fn
    return d


def kappe(y, r, h=.055, c=SI, stoff='metall'):
    """Verzierte Metallkappe, die eine Figur von oben fasst."""
    return me(dreh(spline([(r * 1.04, y - h), (r * 1.06, y - h * .72), (r * .92, y - h * .40), (r * .50, y - h * .12), (.010, y), (0, y)], je(voll=4, pc=3, q=1)), 24, stoff, c), c) + me(ringe(y - h, r * 1.03, .006, .010, c, art='kordel'), c) + sum(me(kugel(.0060, 7, stoff, c).t(*ri(i * TAU / 8, r * 1.03, y - h * .62)), c) for i in range(je(voll=8, pc=8, q=4)))


@anhang('zahn', 'Wolfszahn', '#ff5a4a', metall=SI, note='Schwerer Reißzahn in graviertem Silber, daneben ein Büschel Wolfshaar.')
def _(a, k):
    y = FY - .012; a.teil(gl(dorn(kurve([(0, y - .035, 0), (.006, y - .11, 0), (-.002, y - .20, .0), (-.036, y - .285, 0), (-.082, y - .335, 0)]), .050, .002, 20, 'knochen', ('#d8b47c', '#fffaee'), 6, seed=2, rille=.05), .55) + kappe(y, .050) + zierband(y - .078, y - .054, .053, .052, SI, rand=.005, wdh=.5) + auge_stein((0, y - .066, .054), (0, 0, 1), .014, ('#c01010', '#ff8070'), SI, 8), k)
    for i in range(je(voll=9, pc=7, q=4)): w = i * TAU / je(voll=9, pc=7, q=4); kf = a.kn(f'Haar{i % 3}', (.0, y - .03, 0), k, ruhe=dict(r=[((0, 0, 1), 5, 2, i * .3), ((1, 0, 0), 4, 3, i * .2)])) if i < 3 else f'Haar{i % 3}'; p = A3(.050, y - .05, 0) + ri(w, .010); a.teil(dorn(kurve([p, p + ri(w, .010) + A3(.016, -.06, 0), p + ri(w, .016) + A3(.022, -.14 - .03 * (i % 3), 0)]), .0085, .0005, 5, 'samt', ('#5a5a66', '#c8c8d8'), 2, rille=0), kf)


@anhang('seide', 'Spinnenseide', '#c8d8ff', band='#d8d8e8', metall=SI, note='Knäuel aus gesponnenem Mondlicht. Eine winzige Spinne läuft unermüdlich darum herum.')
def _(a, k):
    c = A3(0, FY - .125, 0); r = .098; g = np.random.default_rng(5); m = gl(kugel(r * .95, 26, 'weiss', '#8a9cff').stoff('leucht').t(*c), 0)
    for i in range(je(voll=26, pc=18, q=9)): ax = norm(g.normal(0, 1, 3)); u = norm(np.cross(ax, [.3, .5, .8])); v = np.cross(ax, u); t = np.linspace(0, TAU, je(voll=34, pc=22, q=11) + 1)[:-1]; e = g.uniform(-.35, .35); m = m + gl(rohr(c + (np.cos(t)[:, None] * u + np.sin(t)[:, None] * v) * r * np.sqrt(1 - e * e) * 1.0 + ax * e * r, .0052, je(voll=6, pc=5, q=3) / S.q, 'samt', ['#ffffff', '#dce4ff', '#c0ccf4'][i % 3], geschlossen=True), .6)
    a.teil(m + kappe(FY - .004, .034, .040) + sum(rohr(kurve([c + ri(w, r * .8, -r * .5), c + ri(w, r * .7, -r * 1.3), c + ri(w + .4, r * .2, -r * 1.9 - .02 * (w > 2))]), .0022, 4, 'weiss', '#c8dcff').stoff('leucht') for w in (.4, 2.4, 4.4)), k)
    kb = a.kn('Bahn', c, k, dreh=((.25, 1, .1), .10, .3, .6, 1)); p = c + A3(0, 0, r + .010); a.teil(gl(kugel(.018, 14, 'lack', '#3a2a50').s_(1.0, 1.25, .85).t(*(p + A3(-.010, 0, .006))) + kugel(.0115, 10, 'lack', '#4a3868').t(*(p + A3(.014, 0, .004))), .6) + sum(kugel(.0032, 6, 'weiss', '#ff5070').stoff('leucht').t(*(p + A3(.024, s * .005, .008))) for s in (1, -1)) + rune('raute', .016, .0018, '#ff5070').r(0, 0, 90).t(*(p + A3(-.012, 0, .0215))), kb)
    for s in (1, -1):
        for i in range(4): q0 = p + A3(.012 - .007 * i, s * .006, .003); an = .75 - i * .5; q = p + A3(np.sin(an) * .044 - .002, s * (.030 + .006 * (i in (1, 2))), -.014); kn = a.kn(f'Bein{"r" if s > 0 else "l"}{i}', q0, kb, ruhe=dict(r=[((0, 0, 1), 15, 16, .25 * i + .5 * (s > 0)), ((1, 0, 0), 7, 16, .25 * i + .25)])); a.teil(gl(rohr(kurve([q0, (q0 + q) / 2 + A3(0, s * .004, .020), q]), lambda t: .0033 * (1 - .6 * t), 5, 'lack', '#5a4880'), .5), kn)


@anhang('stachel', 'Wespenstachel', '#ffc020', metall='#8a6a4a', note='Goldschwarz geringelt und spitz. Die Flügel surren, an der Spitze hängt ein Gifttropfen.')
def _(a, k):
    y = FY - .010; pr = [(0, y), (.022, y - .008), (.040, y - .030), (.052, y - .070), (.054, y - .110), (.044, y - .155), (.028, y - .195), (.012, y - .225), (.008, y - .235)]; m = gl(dreh(spline(pr[::-1], je(voll=9, pc=6, q=2)), 26, 'lack', '#ffffff', mod=lambda w, q: 1 + .035 * np.sin((q - y) * 150)), .8); st = np.sin((m.P[:, 1] - y) * 75) > .1; m.C = np.where(st[:, None], lin('#2a1a14'), lin('#ffb414')); a.teil(m + gl(dorn(kurve([(0, y - .225, 0), (.004, y - .29, 0), (.018, y - .355, 0)]), .013, .0006, 10, 'horn', ('#3a2014', '#d89040'), 4, rille=0), .8) + sum((rohr(kurve([ri(w, .046, y - .06), ri(w, .066, y - .075)], 3), .0012, 4, 'samt', '#ffe8a0') for w in np.arange(je(voll=16, pc=10, q=0)) * 2.4), M()), k)
    a.kn('Gift', (.019, y - .362, 0), k, ruhe=dict(s=[(.25, 2, 0)], t=[((0, -.006, 0), 2, 0)])); a.teil(tropfenstein(.0095, .032, 7, ('#58b004', '#e8ff60'), 3).t(.019, y - .368, 0), 'Gift')
    for s in (1, -1):
        for j in range(2): p = A3(s * .020, y - .030, -.030); kf = a.kn(f'Fluegel{j}{"r" if s > 0 else "l"}', p, k, ruhe=dict(r=[((0, 0, 1), 9, 24, 0), ((0, 1, 0), 20, 24, .25)])); m = beidseits(blaetter(p[None], norm(A3(s * (.9 - .3 * j), -1 + .35 * j, -.25))[None], A3(0, .2, -1)[None], .17 - .04 * j, .062, lin('#e8f4ff')[None], 'oval', je(voll=4, pc=3, q=1), 'blatt', 'atlas', weich=.4, falz=.06, haeng=.05), .0015); a.teil(gl(m, .85), kf)


@anhang('schuppe', 'Natternschuppe', '#3aff8a', metall=GO, note='Drei schillernde Schuppen mit Goldrand, die leise aneinander klappern.')
def _(a, k):
    a.teil(kappe(FY - .004, .030, .036, GO), k)
    for i, (x, r, s, c) in enumerate([(-.040, -16, .82, '#1a8a6a'), (.040, 16, .82, '#2aa86a'), (0, 0, 1.05, '#20c080')]):
        L = [(-.058, -.075), (-.040, -.022), (0, 0), (.040, -.022), (.058, -.075), (.050, -.140), (.026, -.195), (0, -.225), (-.026, -.195), (-.050, -.140)]; P = np.asarray(spline([(p[0], p[1], 0) for p in L + L[:1]], je(voll=5, pc=3, q=1)))[:-1, :2]; m = platte(P[::-1], .014, .005, 'schuppe', c, woelb=.022); q = m.P; m.C = m.C * misch('#ffffff', '#90fff0', np.clip(np.sin(q[:, 1:2].ravel() * 40 + q[:, 0] * 30) * .5 + .4, 0, 1)); m = gl(m, .72) + me(rohr([(a_, b_, .010) for a_, b_ in P], .0060, je(voll=7, pc=6, q=4) / S.q, 'metall', GO, geschlossen=True), GO) + sum(gl(rohr(kurve([(0, -.02, .030), (e * .028, -.10, .026), (e * .018, -.18, .018)]), lambda t: .0035 * (1 - .7 * t), 5, 'metall', '#b0ffd8'), .9) for e in (1, -1)) + (kugel(.0125, 10, 'weiss', '#50ff98').s_(1, 1.4, .6).stoff('leucht').t(0, -.085, .030) if i == 2 else M())
        kf = a.kn(f'Schuppe{i}', (0, FY - .030, .004 * i), k, ruhe=dict(r=[((0, 0, 1), 5, 2, i * .33), ((1, 0, 0), 7, 3, i * .27)])); a.teil(m.s_(s).r(0, 0, r).t(x * .25, FY - .030, -.012 + .014 * (i == 2)), kf)


@anhang('klaue', 'Drachenklaue', '#ff5a10', metall=GO, note='Schwarze Drachenkralle mit glühenden Rissen, gefasst in Gold.')
def _(a, k):
    y = FY - .012; mitte = np.asarray(spline([(0, y - .035, 0), (.010, y - .11, 0), (.004, y - .20, 0), (-.034, y - .29, 0), (-.090, y - .345, 0)], 12))
    def riss(w, t0, t1, i):   # leuchtende Ader, die der Krümmung der Klaue folgt und zur Spitze hin ausläuft
        n = je(voll=18, pc=13, q=6); tt = np.linspace(t0, t1, n); ii = tt * (len(mitte) - 1); c = np.stack([np.interp(ii, np.arange(len(mitte)), mitte[:, q]) for q in range(3)], 1); tg = np.gradient(c, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None]; b = np.cross(tg, [0, 0, 1.]); b /= np.linalg.norm(b, axis=1)[:, None]; ww = w + .16 * np.sin(tt * 23 + i * 2); d = np.cos(ww)[:, None] * b + np.sin(ww)[:, None] * A3(0, 0, 1)
        return rohr(c + d * (.053 * (1 - tt) ** .80 * 1.0 + .0004)[:, None], lambda q: .0050 * np.sin(np.pi * np.clip(q, .06, .97)) + .0006, 5, 'weiss', '#ff6a14').stoff('leucht')
    m = gl(dorn(kurve([(0, y - .035, 0), (.010, y - .11, 0), (.004, y - .20, 0), (-.034, y - .29, 0), (-.090, y - .345, 0)]), .053, .0015, 20, 'horn', ('#241418', '#5a4048'), 7, seed=4, rille=.07), .6); a.teil(m + kappe(y, .053, .055, GO) + sum(riss(w, .16 + .03 * (i % 2), .80 - .10 * (i % 3), i) for i, w in enumerate((.3, 1.55, 2.8, 4.1, 5.3))) + sum(gl(platte([(-.018, .0), (0, -.030), (.018, .0), (.012, .016), (-.012, .016)], .006, .002, 'schuppe', '#a03020', woelb=.004, unten=False).r(6, 0, 0).t(0, y - .062, .052).r(0, i * 60, 0), .5) for i in range(6)) + me(kugel(.010, 8, 'metall', GO).t(0, y - .01, 0), GO), k)
    a.kn('Glut', (0, y - .16, 0), k, ruhe=dict(s=[(.12, 5, 0)])); a.teil(schein((-.005, y - .18, 0), .13, '#ff5a10', (0, 0, 1)) + flammen((-.080, y - .335, 0), (-.5, .4, 0), .075, .045, '#ff7a1c', 2, 0, 3), 'Glut')


@anhang('sanduhr', 'Sanduhr', '#ffcf60', metall=GO, note='Feiner Goldsand rinnt durch das Glas. Ist er durchgelaufen, dreht sich die Uhr von selbst um.')
def _(a, k):
    c = FY - .145; um = lambda p: dict(r=[((0, 0, 1), 180 * (np.clip((p - .40) / .10, 0, 1) ** 2 * (3 - 2 * np.clip((p - .40) / .10, 0, 1)) + np.clip((p - .90) / .10, 0, 1) ** 2 * (3 - 2 * np.clip((p - .90) / .10, 0, 1))))]); ku = a.kn('Uhr', (0, c, 0), k, extra={'Idle': um})
    a.teil(me(rohr(kurve([(0, FY, 0), (.082, FY - .012, 0), (.092, c, 0)]), .0065, 8, 'metall', GO) + rohr(kurve([(0, FY, 0), (-.082, FY - .012, 0), (-.092, c, 0)]), .0065, 8, 'metall', GO), GO) + sum(me(setz(kugel(.013, 10, 'metall', GO).s_(1, .7, 1), (s * .092, c, 0), (s, 0, 0)), GO) for s in (1, -1)), k)
    m = M()
    for s in (1, -1): m = m + me(dreh(spline([(.0, .098), (.050, .098), (.058, .104), (.058, .112), (.044, .120), (0, .124)], 2), 28, 'metall', GO).s_(1, s, 1) if s > 0 else dreh(spline([(.0, .098), (.050, .098), (.058, .104), (.058, .112), (.044, .120), (0, .124)], 2), 28, 'metall', GO).r(180, 0, 0), GO).t(0, c, 0) + me(ringe(0, .050, .007, .008, GO, art='perl').t(0, c + s * .098, 0), GO)
    m = m + me(torus(.0595, .0060, 40, 8, stoff='metall', c=GO) + sum(setz(ringe(.0, .0068, .0045, .012, GO) + rohr([(0, 0, 0), (0, .030, 0)], .0045, 8, 'metall', GO), (s * .062, 0, 0), (s, 0, 0)) for s in (1, -1)), GO).t(0, c, 0)
    for i in range(4): w = (i + .5) * TAU / 4; m = m + me(dreh(spline([(.0055, -.10), (.0085, -.05), (.0045, 0), (.0085, .05), (.0055, .10)], je(voll=4, pc=3, q=1)), 9, 'metall', GO).t(*ri(w, .048, c)), GO)
    m = m + glasrippen([(.036, -.096), (.041, -.070), (.027, -.025), (.0075, 0), (.027, .025), (.041, .070), (.036, .096)], 10).t(0, c, 0); a.teil(m, ku)
    for s, ph in ((1, 0), (-1, .5)):   # oben schrumpft, unten wächst (im Glas sichtbar als leuchtender Kegel davor)
        def f(p, s=s): q = np.where(p < .45, p / .45, np.where(p < .95, 1 - (p - .45) / .5, 0)); v = (1 - q if s > 0 else q); return dict(s=np.stack([.35 + .65 * v, .12 + .88 * v, .35 + .65 * v], -1))
        ks = a.kn('Sand' + 'ou'[s < 0], (0, c + s * .088, 0) if s < 0 else (0, c + .012, 0), ku, extra={'Idle': f}); a.teil(dreh(spline([(.0, -.088), (.0405, -.086), (.0415, -.066), (.022, -.036), (0, -.024)], 2) if s < 0 else spline([(0, .010), (.029, .026), (.0415, .062), (.0405, .070), (0, .066)], 2), 20, 'weiss', '#ffc848').stoff('leucht').t(0, c, 0), ks)
    a.teil(lichtband([(0, c + .02, 0), (0, c - .08, 0)], .010, '#ffd860', FADEN, (1, 0, 0)) + lichtband([(0, c + .02, 0), (0, c - .08, 0)], .010, '#ffd860', FADEN, (0, 0, 1)), k)


@anhang('korken', 'Unberührter Korken', '#ffb090', metall='#c8a878', note='Nie gezogen: Korken mit Drahtkörbchen und Wachssiegel. Aus dem Flaschenhals perlt es trotzdem.')
def _(a, k):
    y = FY - .018; m = gl(dreh(spline([(0, y), (.030, y), (.056, y - .010), (.060, y - .030), (.050, y - .052), (.044, y - .064), (.044, y - .130), (0, y - .132)][::-1], je(voll=3, pc=2, q=1)), 26, 'moos', '#d8a468', mod=lambda w, q: 1 + .025 * np.sin(5 * w + q * 90)), 0) + rune('haus', .034, .0040, '#ff8a50').t(0, y - .100, .0435)
    m = m + me(ringe(y - .056, .052, .006, .008, '#e8c890', art='kordel'), '#e8c890') + sum(me(rohr(kurve([ri(w, .050, y - .056), ri(w, .064, y - .028), ri(w, .040, y - .002), ri(w, .012, y + .004)]), .0036, 6, 'metall', '#e8c890'), '#e8c890') for w in np.arange(4) * TAU / 4 + .4) + me(kugel(.014, 12, 'metall', '#e8c890').s_(1.3, .5, 1.3).t(0, y + .004, 0), '#e8c890')
    m = m + gl(dreh(spline([(.046, y - .115), (.058, y - .118), (.060, y - .134), (.048, y - .142), (.046, y - .19), (.058, y - .235), (.056, y - .245)], je(voll=4, pc=3, q=1)), 28, 'eis', '#3a9a6a'), .9) + gl(platte(np.array([(np.cos(w) * (.030 + .003 * np.sin(3 * w + 1) + .002 * np.sin(7 * w)), np.sin(w) * (.030 + .003 * np.sin(3 * w + 1))) for w in np.linspace(0, TAU, 27)[:-1]]), .010, .004, 'lack', '#d02030'), .6).t(0, y - .175, .045) + me(stern(.018, .004, 5, GO), GO).t(0, y - .175, .053) + sum(gl(rohr(kurve([(s * .010, y - .195, .050), (s * .020, y - .235, .058), (s * .014, y - .265, .054)]), .0065, 6, 'samt', '#d02030', quer=np.array([(1.6, 0), (0, .25), (-1.6, 0), (0, -.25)]) * .0065), .2) for s in (1, -1)); a.teil(m, k)
    for i in range(je(voll=6, pc=6, q=4)): w = i * 2.4; p = ri(w, .018, y - .245); f = lambda p_, i=i: dict(t=y3(-.075 * ((p_ * 3 + i / 6) % 1)) + np.stack([.010 * np.sin(TAU * (p_ * 9 + i / 6)), 0 * p_, 0 * p_], -1), s=np.repeat((np.sin(np.pi * ((p_ * 3 + i / 6) % 1)) * .98 + .02)[:, None], 3, 1)); kb = a.kn(f'Blase{i}', p, k, extra={'Idle': f}); a.teil(kugel(.0070 + .002 * (i % 3), 9, 'weiss', '#a0ffd0').stoff('leucht').t(*p), kb)


@anhang('laeufer', 'Läuferband', '#ff6a5a', band='#c02a2a', metall=GO, note='Rotes Laufband mit zwei goldenen Schwingen, die ungeduldig schlagen.')
def _(a, k):
    c = A3(0, FY - .115, 0); R_ = .088; w = np.linspace(0, TAU, je(voll=60, pc=40, q=20) + 1)[:-1]; m = gl(rohr(np.stack([np.cos(w) * R_, np.sin(w) * R_ + c[1], 0 * w], 1), 1.0, stoff='samt', c='#d82a2a', quer=np.array([(-.010, -.032), (.010, -.032), (.014, 0), (.010, .032), (-.010, .032), (-.012, 0)]), geschlossen=True, up=(0, 0, 1)), .15) + sum(me(rohr(np.stack([np.cos(w) * (R_ + .002), np.sin(w) * (R_ + .002) + c[1], 0 * w + z], 1), .0050, 6, 'metall', GO, geschlossen=True), GO) for z in (.032, -.032)) + sum((me(setz(platte([(-.008, -.018), (.012, 0), (-.008, .018), (-.002, 0)], .004, .001, 'metall', GO).r(90, 0, 0), c + A3(np.cos(e), np.sin(e), 0) * (R_ + .012), (np.cos(e), np.sin(e), 0)), GO)) for e in np.arange(12) * TAU / 12)
    m = m + auge_stein(c - A3(0, R_ + .010, 0), (0, -1, 0), .020, ('#d02010', '#ffc0a0'), GO, 9); a.teil(m, k)
    for s in (1, -1):
        p = c + A3(s * (R_ + .006), .010, 0); kf = a.kn('Schwinge' + 'lr'[s > 0], p, k, ruhe=dict(r=[((0, 1, 0), s * 26, 8, 0), ((0, 0, 1), s * 6, 8, .2)]))
        for i in range(5): a.teil(me(feder(p + A3(0, -.010 * i, 0), (s * (1 - .16 * i), .75 - .36 * i, 0), (0, 0, 1), .125 - .014 * i, .040, ('#e8a030', '#ffe890'), '#fff0b0', .10, n=je(voll=9, pc=7, q=3), seed=i, schlitz=0, stoff='fahne'), '#ffd878'), kf)


@anhang('herz', 'Lebensfunke', '#ff5a7a', metall=GO, note='Ein Herz aus Rubin in goldenem Filigran. Es schlägt.')
def _(a, k):
    c = FY - .115; t = np.linspace(0, TAU, je(voll=60, pc=44, q=18) + 1)[:-1]; H = np.stack([16 * np.sin(t) ** 3, 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)], 1) * .0056
    schlag = lambda p: dict(s=np.repeat((1 + .15 * np.exp(-((((p * 8) % 1) - .15) / .055) ** 2) + .10 * np.exp(-((((p * 8) % 1) - .38) / .070) ** 2))[:, None], 3, 1)); kh = a.kn('Herz', (0, c, 0), k, extra={'Idle': schlag})
    n = len(H); R = [(1.0, 0), (.86, .020), (.52, .036), (.0, .040)]; P = [np.c_[H * r, np.full(n, z)] for r, z in R] ; T = []
    for s in (1, -1):
        for j in range(3):
            for i in range(n): i1 = (i + 1) % n; A_, B_, C_, D_ = P[j][i] * [1, 1, s], P[j][i1] * [1, 1, s], P[j + 1][i] * [1, 1, s], P[j + 1][i1] * [1, 1, s]; T += [(A_, B_, C_), (B_, D_, C_)] if j < 2 else [(A_, B_, C_)]
    T = np.array(T); fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); l = np.linalg.norm(fn, axis=1); T, fn = T[l > 1e-9], fn[l > 1e-9] / l[l > 1e-9][:, None]; um = (fn * T.mean(1)).sum(1) < 0; T[um] = T[um][:, ::-1]; fn[um] *= -1; from bau import uv; g = np.random.default_rng(2); Q = T.reshape(-1, 3); m = M(Q, np.repeat(fn, 3, 0), uv('kristall', Q[:, 1], Q[:, 0]), None, None, np.arange(len(Q)).reshape(-1, 3)).stoff('leucht'); m.C = misch('#c00828', '#ff6a90', np.clip(.5 + Q[:, 1] * 4, 0, 1)) * np.repeat(g.uniform(.82, 1.15, len(T)), 3)[:, None]; m.G = np.zeros(len(Q)); m = m.t(0, c, 0)
    a.teil(m + schein((0, c, 0), .15, '#ff3a60', (0, 0, 1)), kh); a.teil(me(rohr([(x * 1.10, y_ * 1.08 + c, 0) for x, y_ in H], .0068, je(voll=9, pc=7, q=4) / S.q, 'metall', GO, geschlossen=True), GO) + me(sum(rohr(kurve([(s * .012, c + .032, .043), (s * .050, c + .058, .030), (s * .076, c + .022, .020), (s * .046, c - .010, .036), (s * .028, c + .014, .044)]), .0032, 5, 'metall', GO) for s in (1, -1)), GO) + sum(me(kugel(.0075, 8, 'metall', GO).t(H[i, 0] * 1.14, H[i, 1] * 1.12 + c, 0), GO) for i in range(0, n, max(1, n // 10))) + me(rohr([(0, c + .030, 0), (0, FY, 0)], .006, 7, 'metall', GO), GO), k)


@anhang('engel', 'Schutzfeder', '#fff0c0', metall=GO, note='Ein Paar weißer Schwingen unter einem Heiligenschein, sanft schlagend.')
def _(a, k):
    c = FY - .100; a.teil(tropfenstein(.026, .115, 8, ('#ffc850', '#fffbe0'), 3).t(0, c - .010, 0) + kappe(FY - .004, .020, .030, GO) + schein((0, c, 0), .13, '#ffe8a0', (0, 0, 1)), k)
    a.kn('Schein', (0, FY + .012, 0), k, ruhe=dict(t=[((0, .008, 0), 2, 0)], r=[((1, 0, 0), 8, 2, .2)]), dreh=((0, 1, 0), .1, .3, .6, 1)); a.teil(torus(.060, .0055, 34, 7, stoff='weiss', c='#ffe890').stoff('leucht').t(0, FY + .012, 0), 'Schein')
    for s in (1, -1):
        p = A3(s * .018, c + .020, 0); k0 = a.kn('Arm' + 'lr'[s > 0], p, k, ruhe=dict(r=[((0, 1, 0), s * 24, 4, 0), ((0, 0, 1), s * 5, 4, .15)])); q = p + A3(s * .070, .040, 0); k1 = a.kn('Hand' + 'lr'[s > 0], q, k0, ruhe=dict(r=[((0, 1, 0), s * 20, 4, -.12)]))
        for i in range(6): t = i / 5; e = p + (q - p) * t; a.teil(gl(feder(e, (s * (.25 + .2 * t), -1, 0), (0, 0, 1), .11 + .05 * t, .040, ('#f0f0ff', '#ffffff'), '#fff0c8', .06, n=je(voll=9, pc=7, q=3), seed=i, schlitz=1), .25), k0)
        for i in range(6): t = i / 5; e = q + A3(s * .040 * t, -.004 * i, 0); a.teil(gl(feder(e, (s * (.45 + .75 * t), -1 + .50 * t, 0), (0, 0, 1), .19 - .020 * i * .6, .042, ('#ffffff', '#f4f4ff'), '#fff0c8', .06, n=je(voll=11, pc=8, q=3), seed=i + 9, schlitz=2), .25), k1)
        a.teil(gl(rohr(kurve([p, (p + q) / 2 + A3(0, .014, .003), q]), .0095, 7, 'gefieder', '#ffffff'), .3), k0); a.teil(gl(rohr(kurve([q, q + A3(s * .024, .004, 0), q + A3(s * .042, -.018, 0)]), lambda t: .0095 * (1 - .5 * t), 7, 'gefieder', '#ffffff'), .3), k1)


@anhang('muenze', 'Glücksmünze', '#ffd850', metall=GO, note='Alte Königsmünze mit Krone und Rune, geriffelter Rand. Sie dreht sich, sobald man nicht hinschaut.')
def _(a, k):
    c = FY - .108; r = .092; kk = a.kn('Muenze', (0, c, 0), k, dreh=((0, 1, 0), .12, .5, 1.1, 3), ruhe=dict(r=[((1, 0, 0), 4, 2, 0)])); m = me(reif(r * .95, profil(r * .075, .012, .3), 60, 'metall', GO), GO).r(90, 0, 0) + sum(me(quader(.0035, .021, .0050, 'metall', .001, c=GO2), GO2).t(r * 1.03, 0, 0).r(90, 0, 0).r(0, 0, i * 360 / je(voll=48, pc=32, q=16)) for i in range(je(voll=48, pc=32, q=16))) + sum(gl(platte(kreis2d(r * .90, 40), .005, 0, 'metall', '#ffd468', woelb=.010, unten=False), .42).r(0, 0 if s > 0 else 180, 0) for s in (1, -1))
    kr = [(-.042, -.024), (.042, -.024), (.050, .026), (.024, .006), (0, .040), (-.024, .006), (-.050, .026)]
    for s in (1, -1):
        f = me(platte(kr, .009, .003, 'metall', GO), GO).t(0, .004, .004) if s > 0 else rune('omega', .080, .0062, '#ffb020').t(0, 0, .008); f = f + (sum(brillant(.0085, 7, (['#c00828', '#ff6080'], ['#0838d0', '#60a0ff'], ['#c00828', '#ff6080'])[i], i).r(90, 0, 0).t(x, y_, .014) for i, (x, y_) in enumerate([(-.028, -.012), (0, -.010), (.028, -.012)])) if s > 0 else M()) + sum(me(kugel(.0040, 6, 'metall', GO).t(np.cos(w) * r * .76, np.sin(w) * r * .76, .006), GO) for w in np.arange(je(voll=28, pc=20, q=8)) * TAU / je(voll=28, pc=20, q=8)); m = m + f.r(0, 0 if s > 0 else 180, 0)
    a.teil(m.t(0, c, 0), kk); a.teil(me(rohr([(0, FY, 0), (0, c + r, 0)], .0055, 7, 'metall', GO), GO), k)


@anhang('schluessel', 'Dietrich', '#a0c8ff', metall=SI, note='Bund aus drei Schlüsseln: silberner Meisterschlüssel, Messing und ein krummer Dietrich.')
def _(a, k):
    a.teil(me(torus(.034, .0055, 26, 7, stoff='metall', c=SI).r(90, 0, 0).t(0, FY - .030, 0), SI), k)
    def schl(c, l, s, stein):
        m = me(sum(torus(.021, .0065, 18, 7, stoff='metall', c=c).r(90, 0, 0).t(x, y_, 0) for x, y_ in ((0, -.022), (-.024, -.052), (.024, -.052))) + rohr([(0, -.050, 0), (0, -l, 0)], .0085, 9, 'metall', c) + ringe(-.082, .009, .006, .010, c) + ringe(-.098, .009, .004, .006, c) + ringe(-l + .010, .009, .004, .008, c) + kugel(.011, 9, 'metall', c).t(0, -l, 0), c); m = m + me(sum(quader(w, h_, .009, 'metall', .002, c=c).t(.008 + w / 2, -l + y_, 0) for w, h_, y_ in ((.034, .012, .022), (.024, .010, .040), (.036, .012, .058), (.012, .030, .040))), c); return (m + brillant(.013, 8, stein, 2).r(90, 0, 0).t(0, -.044, .002) + brillant(.013, 8, stein, 3).r(-90, 0, 0).t(0, -.044, -.002)).s_(s)
    for i, (r_, c, l, s, st) in enumerate([(-16, GO, .205, .86, ('#c00828', '#ff7090')), (0, SI, .250, 1.05, ('#1060d0', '#90d0ff'))]): ks = a.kn(f'Schluessel{i}', (0, FY - .052, .010 * (2 * i - 1)), k, ruhe=dict(r=[((0, 0, 1), 6, 2, i * .4), ((1, 0, 0), 6, 3, i * .3)])); a.teil(schl(c, l, s, st).r(0, 18 - 36 * i, r_ * -1).t(0, FY - .048, .010 * (2 * i - 1)), ks)
    ks = a.kn('Haken', (0, FY - .052, 0), k, ruhe=dict(r=[((0, 0, 1), 8, 2, .7), ((1, 0, 0), 5, 3, .5)])); a.teil(me(torus(.012, .004, 12, 6, stoff='metall', c='#8a8898').r(90, 0, 0).t(0, -.008, 0) + rohr(kurve([(0, -.02, 0), (0, -.14, 0), (.002, -.20, 0), (.016, -.225, 0), (.030, -.214, 0)]), .0052, 7, 'metall', '#8a8898'), '#a8a4b8').r(0, 0, -20).t(0, FY - .052, 0), ks)


@anhang('kelch', 'Kleiner Kelch', '#ffb040', metall=GO, note='Prunkkelch mit Edelsteinen. Der glühende Trank darin schwappt, verschüttet aber nie etwas.')
def _(a, k):
    y = FY - .030; m = me(dreh(spline([(.0, y - .225), (.060, y - .225), (.064, y - .215), (.042, y - .200), (.016, y - .185), (.012, y - .160), (.024, y - .148), (.012, y - .136), (.014, y - .120), (.044, y - .100), (.062, y - .070), (.066, y - .025), (.070, y - .004), (.066, y), (.060, y - .006), (.056, y - .040)], je(voll=5, pc=3, q=1)), 34, 'metall', GO, mod=lambda w, q: 1 + .025 * np.cos(8 * w) * np.exp(-((q - y + .09) / .025) ** 2)), GO) + zierband(y - .052, y - .022, .0655, .0675, '#ffe098', rand=.005, wdh=.6) + sum(auge_stein(ri(w, .0565, y - .078), norm(ri(w, 1, -.45)), .012, [('#c00828', '#ff6080'), ('#0838d0', '#60a0ff'), ('#008a38', '#50f090')][i % 3], GO, 8, i) for i, w in enumerate(np.arange(6) * TAU / 6)) + me(ringe(y - .218, .062, .004, .006, GO, art='perl'), GO)
    for s in (1, -1): m = m + me(rohr(kurve([(s * .066, y - .012, 0), (s * .100, y - .008, 0), (s * .108, y - .045, 0), (s * .078, y - .078, 0), (s * .054, y - .088, 0)]), .0062, 8, 'metall', GO) + rohr(kurve([(s * .068, y - .010, 0), (s * .040, y + .022, 0), (0, FY, 0)]), .0042, 6, 'metall', GO), GO)
    a.teil(m, k); kt = a.kn('Trank', (0, y - .014, 0), k, ruhe=dict(r=[((1, 0, 0), 9, 3, 0), ((0, 0, 1), 9, 3, .25)])); a.teil(dreh([(0, y - .012), (.030, y - .013), (.058, y - .014), (.050, y - .040), (0, y - .046)][::-1], 26, 'weiss', '#ff5a20').stoff('leucht') + schein((0, y, 0), .090, '#ff9a30', (0, 1, 0)) + flammen((0, y - .012, 0), (0, 1, 0), .10, .055, '#ffa030', 2, 0, 4), kt)


@anhang('feder', 'Schreibfeder', '#6a8aff', metall=GO, note='Pfauenblaue Schreibfeder mit Goldspitze. An der Feder hängt immer noch ein Tropfen leuchtender Tinte.')
def _(a, k):
    n = a.kette('Kiel', [(0, FY - .020, 0), (.006, FY - .14, 0), (.004, FY - .26, 0)], k, fn=lambda j: dict(ruhe=dict(r=[((0, 0, 1), 3 + 2 * j, 2, -j * .15), ((1, 0, 0), 4 + 2 * j, 3, -j * .12)])))
    f = feder((0, FY - .325, 0), (0, 1, 0), (0, 0, 1), .30, .120, ('#2a48d8', '#70d8ff'), '#ffe8a0', .20, n=je(voll=28, pc=20, q=8), seed=3, schlitz=5, bind=0); f.P[:, 2] += -.0; f = f.r(0, 0, 0); a.entlang(gl(f, .35), n, 1.0)
    a.teil(me(rohr([(0, FY - .30, 0), (0, FY - .345, 0)], .0095, 9, 'metall', GO) + ringe(FY - .312, .010, .003, .005, GO) + ringe(FY - .338, .010, .003, .006, GO), GO) + me(dorn([(0, FY - .340, 0), (0, FY - .362, 0), (0, FY - .392, 0)], .012, .0008, 8, 'metall', (GO, '#fff0b0'), 3, rille=0), '#ffffff'), n[-1]); a.teil(kappe(FY - .004, .012, .024, GO) + auge_stein((0, FY - .050, .010), (0, 0, 1), .012, ('#1038d0', '#80c8ff'), GO, 8), k)
    tr = lambda p: dict(t=y3(-.10 * np.clip((p * 2 % 1 - .55) / .45, 0, 1) ** 2), s=np.repeat((np.where(p * 2 % 1 < .55, (p * 2 % 1) / .55, 1 - np.clip((p * 2 % 1 - .85) / .15, 0, 1)) * .98 + .02)[:, None], 3, 1)); kt = a.kn('Tinte', (0, FY - .394, 0), n[-1], extra={'Idle': tr}); a.teil(tropfenstein(.0095, .032, 8, ('#1030ff', '#80b0ff'), 2).t(0, FY - .404, 0), kt)


@anhang('tinte', 'Tintenfass', '#5a6aff', metall=GO, note='Geschliffenes Fass mit Sternentinte. Im Glas kreist eine Rune.')
def _(a, k):
    y = FY - .035; m = gl(facetten([(.020, -.035, 0), (.030, -.050, 0), (.074, -.072, 0), (.080, -.105, 0), (.080, -.160, 0), (.066, -.180, 0)], 8, '#1018a0', '#5a78ff', 'kristall', 'leucht', seed=4, streu=.22), 0).t(0, y, 0) + me(dreh(spline([(.0, .004), (.018, .004), (.030, -.004), (.032, -.022), (.026, -.030), (.026, -.040), (.034, -.046), (.030, -.052)][::-1], 3), 26, 'metall', GO), GO).t(0, y, 0) + zierband(y - .024, y - .008, .0325, None, '#ffe098', rand=.004, wdh=.4) + me(ringe(y - .180, .066, .006, .010, GO, art='kordel') + kugel(.011, 9, 'metall', GO).t(0, y + .010, 0), GO) + sum(me(dorn(kurve([ri(w, .064, y - .180), ri(w, .086, y - .192), ri(w, .080, y - .210)]), .011, .003, 8, 'metall', (GO, '#ffe090'), 3, rille=0), '#ffffff') for w in np.arange(4) * TAU / 4 + TAU / 8); m = m + me(platte([(-.036, -.026), (.036, -.026), (.040, 0), (.036, .026), (-.036, .026), (-.040, 0)], .006, .002, 'metall', GO), GO).t(0, y - .132, .072) + rune('sigma', .038, .0040, '#5a78ff').t(0, y - .132, .080); a.teil(m, k)
    kr = a.kn('Runen', (0, y - .125, 0), k, dreh=((0, 1, 0), .14, .4, .9, 2)); a.teil(sum(rune(q, .032, .0036, '#7a98ff').t(0, y - .125 + .020 * np.sin(i * 2.1), .100).r(0, 45 + i * 90, 0) for i, q in enumerate(['gamma', 'raute', 'haken', 'blitz'])) + schein((0, y - .125, 0), .145, '#4a60ff', (0, 0, 1)), kr)


@anhang('runenstein', 'Runenstein', '#b48cff', metall=SI, note='Bruchstück eines Runentors. Die Rune glüht, drei Splitter kreisen darum.')
def _(a, k):
    c = FY - .125; g = lambda P: sdf.smax(sdf.ellipsoid(P, A3(0, c, 0), A3(.074, .112, .044)), np.abs(P[:, 2]) - .030, .012) + .005 * np.sin(P[:, 0] * 60 + 1) * np.sin(P[:, 1] * 44) + .003 * np.sin(P[:, 1] * 130 + P[:, 0] * 90); m = gl(weichform(g, (-.11, c - .14, -.06), (.11, c + .14, .06), .0060, 2600, 'atlas', '#8a88a0', 'stein', pc=.7, q=.2), .15); a.teil(m + rune('omega', .120, .0085, '#a060ff').t(0, c, .030) + rune('raute', .100, .0080, '#a060ff').r(0, 180, 0).t(0, c, -.030) + kappe(FY - .002, .034, .042) + sum(kugel(.013, 9, 'moos', '#6a9a48').s_(1, .5, 1).t(*p) for p in ((.045, c + .066, .012), (-.055, c - .052, .014), (.030, c + .084, -.01))) + schein((0, c, .0), .16, '#9a50ff', (0, 0, 1)), k)
    kr = a.kn('Splitter', (0, c, 0), k, dreh=((.15, 1, .1), .10, .4, .9, 2)); a.teil(sum(setz(facetten([(0, -.022, 0), (.013, -.004, 0), (.010, .010, 1), (0, .024, 1)], 5, '#6a6880', '#b8b4d0', 'stein', 'atlas', seed=i), ri(i * TAU / 3, .118, c + .035 * np.sin(i * 2)), (.3, 1, .2 * i)) + tropfenstein(.0070, .028, 5, ('#7a30f0', '#e0c0ff'), i).t(*ri(i * TAU / 3 + .9, .112, c - .03 * i + .02)) for i in range(3)), kr)


@anhang('grubenlampe', 'Grubenlampe', '#ffc04a', metall='#c89858', note='Messinglaterne aus der Grube mit echter kleiner Flamme.')
def _(a, k):
    ME = '#d8a050'; y = FY - .050; a.teil(me(rohr(kurve([(-.050, y - .030, 0), (-.052, y + .016, 0), (0, FY + .002, 0), (.052, y + .016, 0), (.050, y - .030, 0)]), .0050, 7, 'metall', ME), ME) + me(dreh(spline([(0, y + .024), (.012, y + .022), (.014, y + .010), (.030, y), (.046, y - .018), (.056, y - .030), (.052, y - .038), (.040, y - .040)][::-1], je(voll=3, pc=2, q=1)), 28, 'metall', ME), ME) + me(ringe(y - .034, .053, .005, .006, ME, art='perl'), ME) + me(dreh(spline([(.040, y - .150), (.054, y - .152), (.060, y - .166), (.056, y - .205), (.062, y - .214), (.058, y - .224), (0, y - .226)][::-1], je(voll=3, pc=2, q=1)), 28, 'metall', ME), ME) + zierband(y - .200, y - .172, .0585, .0575, '#ffd890', rand=.004, wdh=.6) + me(sum(rohr([ri(w, .047, y - .038), ri(w, .050, y - .152)], .0048, 7, 'metall', ME) for w in np.arange(5) * TAU / 5) + ringe(y - .095, .050, .003, .005, ME), ME) + glasrippen([(.036, y - .150), (.043, y - .110), (.038, y - .060), (.032, y - .040)], 9, .0022, '#ffe8b0') + me(setz(ringe(0, .012, .004, .010, ME) + kugel(.006, 7, 'metall', ME).t(0, .014, 0), (.060, y - .186, 0), (1, 0, 0)), ME), k)
    kf = a.kn('Flamme', (0, y - .145, 0), k, ruhe=dict(s=[((.06, .16, .06), 7, 0), ((.05, .10, .05), 11, .3)], r=[((0, 0, 1), 5, 5, 0)])); a.teil(flammen((0, y - .150, 0), (0, 1, 0), .100, .075, '#ffa020', 3, 0, 2) + schein((0, y - .100, 0), .165, '#ffa830', (0, 0, 1)) + schein((0, y - .100, 0), .165, '#ffa830', (1, 0, 0)), kf)


def glasrippen(prof, n=8, r=.0024, c='#e8f8ff'):
    """Klares Glas: nur die Lichtkanten sind da, der Inhalt bleibt sichtbar."""
    P = spline(prof, je(voll=5, pc=4, q=2)); return gl(sum(rohr([ri(i * TAU / n, a_, b_) for a_, b_ in np.asarray(P)[:, :2]], r, je(voll=5, pc=4, q=3) / S.q, 'kristall', c) for i in range(je(voll=n, pc=n, q=n // 2))), .95)


def kristallherz(a, k, c0, c1, glanz, fass, n=6, r=.044, h=.20, seed=3):
    """Elementkristall in der Mitte, dreht sich; Rückgabe Mitte y."""
    c = FY - .140; ks = a.kn('Kristall', (0, c, 0), k, ruhe=dict(t=[((0, .005, 0), 2, 0)]), dreh=((0, 1, 0), .06, .3, .8, 2)); a.teil(tropfenstein(r, h, n, (c0, c1), seed).t(0, c, 0) + schein((0, c, 0), .155, glanz, (0, 0, 1)) + schein((0, c, 0), .155, glanz, (1, 0, 0)), ks); a.teil(kappe(FY - .002, .022, .030, fass), k); return c


@anhang('kr_feuer', 'Feuerkristall', '#ff6a20', metall=GO, note='Glutkristall in Drachenkrallen, umzüngelt von Flammen.')
def _(a, k):
    c = kristallherz(a, k, '#d02004', '#ffc040', '#ff5a10', GO)
    a.teil(sum(me(dorn(kurve([ri(w, .016, FY - .020), ri(w, .056, FY - .045), ri(w, .064, c + .02), ri(w, .038, c - .036)]), .0095, .001, 9, 'metall', ('#e89a30', '#ffe090'), 4, rille=0), '#ffffff') for w in np.arange(4) * TAU / 4), k); kf = a.kn('Feuer', (0, c - .06, 0), k, ruhe=dict(s=[((.08, .14, .08), 6, 0)]), dreh=((0, 1, 0), .06, .2, .5, 1)); a.teil(sum(flammen(ri(i * TAU / 5, .030, c - .075), ri(i * TAU / 5, .22, 1), .19 - .04 * (i % 2), .075, '#ff6a14', 1, 0, i) for i in range(5)), kf)


@anhang('kr_eis', 'Eiskristall', '#8fe4ff', metall=SI, note='Nie schmelzendes Eis, umringt von einer drehenden Schneeflocke.')
def _(a, k):
    c = kristallherz(a, k, '#1468d8', '#a0ecff', '#50c0ff', SI); a.teil(sum(spitze(ri(w, .014, FY - .030), ri(w, .8, -1), .085 + .02 * (i % 2), .013, 6, ('#1c68c0', '#d8f8ff'), 'eis', 'leucht', i, ringe=3) for i, w in enumerate(np.arange(6) * TAU / 6)), k); kf = a.kn('Flocke', (0, c, 0), k, ruhe=dict(r=[((1, 0, 0), 10, 2, 0)]), dreh=((0, 1, 0), -.10, -.4, -1, -3)); a.teil(flocke(.120, b=.0072).t(0, c, 0), kf)


@anhang('kr_sturm', 'Sturmkristall', '#7ab8ff', metall='#a8a8c0', note='Eingefangener Blitz zwischen zwei Elektroden.')
def _(a, k):
    c = kristallherz(a, k, '#1058e0', '#c0e8ff', '#4a9aff', '#a8a8c0', 5); ST = '#8a88a8'
    a.teil(sum(me(rohr(kurve([(s * .018, FY - .022, 0), (s * .080, FY - .035, 0), (s * .092, c + .01, 0), (s * .078, c - .045, 0)]), .0070, 8, 'metall', ST), ST) + me(kugel(.014, 11, 'metall', '#ffd878').t(s * .074, c - .052, 0), '#ffd878') + me(setz(ringe(0, .0075, .004, .006, '#ffd878'), (s * .091, c + .012, 0), (0, 1, 0)), '#ffd878') for s in (1, -1)), k); kb = a.kn('Bogen', (0, c, 0), k, dreh=((0, 1, 0), .25, .7, 1.5, 4)); a.teil(sum(blitz((0, c + .085, 0), ri(i * TAU / 3, .070, c - .045), .034, '#90c8ff', i + 3, .34, 6) for i in range(3)) + sum(blitz(ri(i * TAU / 2, .074, c - .05), ri(i * TAU / 2 + np.pi, .02, c - .11), .028, '#b8e0ff', i + 9, .3, 5) for i in range(2)), kb)


@anhang('kr_natur', 'Naturkristall', '#7aff5a', band='#5a7a2a', metall='#b8e060', note='Ein Samenkristall, umschlungen von einer Ranke mit frischen Blättern.')
def _(a, k):
    c = kristallherz(a, k, '#1a8a10', '#c8ff70', '#60ff20', GO); P = helix(c - .10, FY - .02, lambda q: .050 - .10 * abs(q - c) * .9 + .006, 2.2, n=je(voll=44, pc=30, q=14)); a.teil(rohr(P, lambda t: .0075 * (1 - .4 * abs(2 * t - 1)), je(voll=8, pc=6, q=4) / S.q, 'rinde', '#8a7a3a'), k)
    for i in range(je(voll=7, pc=7, q=5)): p = P[int((i + .5) / 7 * len(P))]; o = norm(p * [1, 0, 1]); kb = a.kn(f'Blatt{i}', p, k, ruhe=dict(r=[(np.cross(o, UP), 9, 2, i * .15), ((0, 1, 0), 8, 3, i * .2)])); a.teil(blatt([p], [o + A3(0, .25 - .1 * (i % 3), 0) + np.cross(o, UP) * .6 * (-1) ** i], [UP], .072, .040, ('#3a9a24', '#c8ff70'), 'oval', haeng=.3, seed=i), kb)


@anhang('kr_arkan', 'Arkankristall', '#d09aff', metall=GO, note='Reine Magie in einem Sternenkranz, in dem Runen aufleuchten.')
def _(a, k):
    c = kristallherz(a, k, '#7a20e0', '#f0c8ff', '#b050ff', GO, 8, .040, .16); kr = a.kn('Kranz', (0, c, 0), k, ruhe=dict(s=[(.04, 3, 0)]), dreh=((0, 0, 1), .05, .25, .6, 2)); m = me(torus(.078, .0055, 36, 7, stoff='metall', c=GO).r(90, 0, 0), GO)
    for i in range(12): w = i * TAU / 12; d = A3(np.cos(w), np.sin(w), 0); m = m + (me(dorn([d * .078, d * (.104 + .024 * (i % 2 == 0))], .0085, .0008, 7, 'metall', ('#e8a030', '#ffe898'), 1, rille=0), '#ffffff') if i % 2 == 0 else setz(tropfenstein(.0075, .034, 5, ('#8a2af0', '#f0d0ff'), i), d * .098, d)) + (setz(brillant(.0080, 7, ('#8a2af0', '#f0d0ff'), i), d * .079 + A3(0, 0, .006), (0, 0, 1)) if i % 3 == 0 else M())
    a.teil(m.t(0, c, 0), kr); a.teil(me(rohr([(0, FY - .02, 0), (0, c + .078, 0)], .005, 6, 'metall', GO), GO), k); kq = a.kn('Runen', (0, c, 0), k, dreh=((0, 1, 0), -.10, -.4, -1, -2)); a.teil(sum(rune(q, .030, .0034, '#d090ff').t(0, c + .030 * np.sin(i * 2.2), .062).r(0, i * 120, 0) for i, q in enumerate(['omega', 'raute', 'sigma'])), kq)


@anhang('kr_schatten', 'Schattenkristall', '#b050ff', metall='#8078a8', note='Dunkler Kristall unter zwei Mondsicheln, umflattert von Rauch.')
def _(a, k):
    ST = '#9088c0'; c = kristallherz(a, k, '#3a08a0', '#e080ff', '#9020ff', ST, 5)
    for j, (s, u) in enumerate(((1, .05), (-1, -.05))):
        t = np.linspace(-1.9, 1.9, je(voll=30, pc=22, q=11)); kr = a.kn(f'Sichel{j}', (0, c, 0), k, dreh=((0, 1, 0), u, u * 5, u * 12, u * 30), ruhe=dict(r=[((1, 0, 0), 6, 2, j * .5)])); a.teil(me(rohr(np.stack([np.sin(t) * .088 * .95, np.cos(t) * -.088 * s + c, 0 * t], 1), lambda q: .0145 * np.sin(np.pi * np.clip(q, .02, .98)) ** 1.2 + .0008, je(voll=10, pc=8, q=5) / S.q, 'metall', ST), ST).r(0, 90 * j, 0), kr)
    kr = a.kn('Rauch', (0, c, 0), k, dreh=((0, 1, 0), .12, .4, 1, 2)); w = np.linspace(0, 4.6, je(voll=30, pc=20, q=10)); a.teil(sum(lichtband(np.stack([np.cos(w + e) * .070, c - .06 + .032 * w * .8, np.sin(w + e) * .070], 1), lambda t: .040 * np.sin(np.pi * np.clip(t, .02, .98)) + .002, '#a030ff', BAND, (0, 1, 0)) for e in (0, np.pi)), kr)

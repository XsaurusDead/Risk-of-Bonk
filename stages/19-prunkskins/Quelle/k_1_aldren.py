from rezept import *
from rezept import _motiv, _stern3, _schulter, _flocke, _umachse
HA = '#eab08a'


@prunk('Aldren', 'Granat', 'Drachenbändiger', 'Drei Drachen folgen seinem Ruf, und sein Mantel ist aus ihren Schuppen gemacht.', ('stolz', 'lauf', 'stampfer', 'bruellen', 'landung', 'held'), dict(boden='flamme', teil='flamme', spur='flamme', stoss='flamme'), dict(G='#ffae1c', GH='#fff0a8', M='#d08a2c', F='#ff3c10'))
def _(w):
    p = w.p; koerper(w, taille=1.02, bauch=.52, rocklang=.22, muster='flamme', hand=HA, umhang=.14); grund_aldren(w); spitzhut(w, y=.128, krempe=.150, hoch=.42, knick=(.10, .04, -.16), kipp=-11, band=p['D'])
    for s in (1, -1): horn(w, 'Head', [kopfp(w, s * .17, .20, .02), kopfp(w, s * .33, .24, .02), kopfp(w, s * .46, .36, -.04), kopfp(w, s * .46, .54, -.02), kopfp(w, s * .36, .68, .08)], .066, '#3a1a1c', '#ffd890', (.16, .45))
    schuppenmantel(w, '#5a1020', p['A'], 4, .17, .13); platten(w, 1, .15, stachel=.16, hebt=.05); armschienen(w, stachel=True); beinschienen(w); stab_kralle(w, 4, .32, .034, .105, .085); zauber_flamme(w, .30, .085)
    gaeste(w, 3, lambda kn, o, i: drachling(w, kn, o, (p['A'], '#e07a1c', '#6a1a4a')[i], (p['L'], '#ffd84a', '#ff7ab0')[i]), R=.92, y=1.35, gr=.21, je=.12, yy=(1.72, 1.10, 1.45))


@prunk('Aldren', 'Jade', 'Jadekaiser', 'Der Himmelsdrache windet sich um seinen Kaiser und weicht nie von seiner Seite.', ('anmut', 'gleiten', 'schwung', 'schweben', 'schwebt', 'herrscher'), dict(boden='blatt', teil='blatt', spur='blatt', stoss='blatt'), dict(B='#c8a030', L='#c8f07a'), hoch=.06)
def _(w):
    p = w.p; koerper(w, taille=1.02, bauch=.52, rocklang=.12, rockweit=1.10, aermel=1.35, muster='stern', hand=HA, umhang=.10); grund_aldren(w, bart_=.72); kaiserhut(w); platten(w, 2, .15, edel=True); schlange(w, r=.082, c0='#1f8a5a', c1='#f0e08a', gr=.27); stab_blume(w, lotus, .14); zauber_kugel(w, .090)


@prunk('Aldren', 'Amethyst', 'Geodenweiser', 'Unter seinem Bart wächst Kristall, und wo er steht, beginnt der Fels zu singen.', ('finster', 'stampf', 'stampfer', 'bruellen', 'aufstieg', 'kampf'), dict(boden='kristall', teil='splitter', spur='kristall', stoss='splitter'))
def _(w):
    p = w.p; koerper(w, taille=1.08, bauch=.55, rocklang=.22, muster='rune', hand=HA, umhang=.20, schulter=None); grund_aldren(w, HW='#d8c8f0', bart_=.56, voll=True); krone(w, 'kristall', 17, .34, zack=(1, .58)); schulterfels(w, '#4a3a68', 1.0, False); schulterkristalle(w, 7, .34); armschienen(w, '#4a3a68'); beinschienen(w, '#4a3a68'); schwingen(w, 'kristall', .82, .7, n=(6, 5, 3), lage=2, farben=('#6a30b8', '#f0c8ff', '#8a4ad8', p['M'], p['MH']), weit=9, je=.6)
    s, ax, o = stab(w); r = np.random.default_rng(2); w.knochen('Stern', 'Staff', o.v(0, .14, 0)); [w.teil(kris(o.v(0, .0, 0), o.v(cos(a) * .10 * q, .30 - .16 * q, sin(a) * .10 * q), .044 - .012 * q, 6, p['G'], '#ffffff', .5, .7), 'Staff', None, leucht(w, .7), rund=False) for a, q in [(0, 0)] + [(i * 1.257, 1) for i in range(5)] + [(i * 1.257 + .6, 1.7) for i in range(5)]]; kelch(w, o, .05); schwebkristall(w, sp(w), .066, .26, 7)
    gaeste(w, 6, lambda kn, o: w.teil(kris(o.v(0, -.5, 0), o.v(0, .6, 0), .19 * o.gr, 6, p['G'], '#ffffff', .5, .1), kn, None, leucht(w, .7), rund=False), R=.72, y=.95, gr=.22, je=.10, yy=(.55, 1.3, .8, 1.5, .6, 1.15))


@prunk('Aldren', 'Bernstein', 'Zeitenwächter', 'Er stellt die Stunde, und die Stunde gehorcht.', ('stolz', 'lauf', 'schwung', 'salut', 'wirbel', 'held'), dict(boden='uhr', teil='zahnrad', spur='uhr', stoss='zahnrad'), dict(A='#c8641c', D='#4a2a1c'))
def _(w):
    p = w.p; koerper(w, taille=1.02, bauch=.55, rocklang=.22, muster='stern', hand='#5a3424', umhang=.16); grund_aldren(w, bart_=.44); o = zylinder(w, .40, .186, '#5a2c1c', band=p['B']); [zahnrad(w, 'Head', o.v(x, y, z), r, tuple(o.d(*n)), 12, d=.02) for x, y, z, r, n in ((.10, .10, .185, .062, (.3, 0, 1)), (.17, .19, .115, .044, (1, 0, .6)), (-.12, .16, .170, .048, (-.5, 0, 1)))]
    for s in (1, -1): c = o.v(s * .085, .035, .235); d = o.d(s * .2, .15, 1); w.teil(reif(c, d, .062, .036, .013, p['M'], 26, vorn=(0, 1, 0)), 'Head'); w.teil(kugelteil(c, (.056, .056, .030), '#ffffff', 16), 'Head', glas(w, c, .056), leucht(w, .5))
    platten(w, 2, .15); [zahnrad(w, f'Arm{s}', V3(s * .335, w.P['Arm1'][1] + .125, .05), .085, (s * .5, .9, .3), 14) for s in (1, -1)]; uhrrad(w, .54); stab_uhr(w); zauber_sanduhr(w); armschienen(w); ketten(w)


@prunk('Aldren', 'Perlmutt', 'Sternengott', 'Planeten sind seine Krone. Er berührt den Boden nur noch aus Höflichkeit.', ('schwebt', 'flug', 'erhebung', 'schweben', 'schwebt', 'herrscher'), dict(boden='galaxie', teil='stern', spur='stern', stoss='stern', schiller=1), dict(A='#3a2a8a', D='#140c3c', L='#e8dcff', B='#f0e8ff'), hoch=.14)
def _(w):
    p = w.p; koerper(w, taille=1.0, bauch=.45, rocklang=.10, rockweit=1.12, aermel=1.30, muster='stern', hand=HA, umhang=.06); grund_aldren(w, HW='#ffffff', bart_=.66, iris='#c070ff', voll=True); krone(w, 'stern', 11, .30, zack=(1, .60)); platten(w, 2, .16, c=p['B']); armillar(w, .80, 3, 1.05); sonnenrad(w, .36, 16, lang=.22, y=.36); stab_planet(w, .095); zauber_planet(w, .095)
    g = w.gruppen['robe']; g.malen.append(lambda P, C, N, g_: misch(misch(C, '#7a3ad0', .55 * maske(S3.nz(P, 3.2, 5, 4), -.05, .5)), '#ffffff', maske(S3.zellen(P, 16, 5)[:, 0], .10, .05))); g.glut = lambda P, C, N, g=None: (lin('#c0a0ff') * maske(S3.zellen(P, 16, 5)[:, 0], .10, .05)[:, None] + lin('#5a20b0') * (.30 * maske(S3.nz(P, 3.2, 5, 4), .0, .6))[:, None])

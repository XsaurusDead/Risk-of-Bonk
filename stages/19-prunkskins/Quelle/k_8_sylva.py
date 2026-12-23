from rezept import *
from rezept import _motiv, _stern3, _schulter, _flocke, _umachse

def rumpf(w, **k): koerper(w, **{**dict(taille=.90, brust=.70, rocklang=.34, umhang=.26, muster='blatt', hand='#b4734a', stiefel='#6a4028'), **k})
def blaetter(w, kn, farben, l=.10, n=3, form='spitz', zick=.12, glut=None):
    """Kleines Blattbüschel für Geweihspitzen und Schultern."""
    def f(q, d, j, s): [w.teil(blatt3(q, a3(d) + V3(.7 * cos(i * 2.1 + j), .3 * sin(i * 2.1), .7 * sin(i * 2.1 + j)), (0, 1, .2), l * (1 - .1 * i), l * .52, *farben[(i + j) % len(farben)], form, 6, .2, .3, .04, 'halm', zick=zick), kn, None, (lambda P, N, C: C * glut) if glut else None, rund=False) for i in range(n)]
    return f


@prunk('Sylva', 'Sakura', 'Kirschblütenfee', 'Wo sie landet, ist Frühling. Auch im Dezember.', ('schwebt', 'gleiten', 'drehung', 'pirouette', 'schwebt', 'anmut'), dict(boden='bluete', teil='bluete', spur='bluete', stoss='bluete', schiller=1), dict(A='#ff9ac0', D='#a03c6a', B='#fff0f6', L='#ffe0ec', G='#ff7ac8', GH='#fff0fa'), hoch=.14)
def _(w):
    p = w.p; rumpf(w, rocklang=.16, rockweit=1.18, umhang=None, hand='#f0c0a8', stiefel='#a85a7a'); grund_sylva(w, HA='#f0c0a8', HR='#ff9ac8', iris='#e84a9a', c2='#ffd0e4', zopf_=False, lang=.70)
    geweih(w, '#8a5a4a', '#ffd8e4', .82, lambda q, d, j, s: [kirschbluete(w, 'Head', a3(q) + V3(.03 * cos(i * 2.1), .03 * sin(i * 2.1), .02 * i), a3(d) + V3(cos(i * 2.1 + j), sin(i * 2.1 + j), .5) * .8, .046) for i in range(3)]); [kirschbluete(w, 'Head', kopfp(w, np.sin(a) * .215, .165, np.cos(a) * .215), (np.sin(a), .7, np.cos(a)), .052) for a in np.radians(np.arange(-150, 180, 33))]
    falter(w, 1.12, '#ff8ac0', '#fff0f8', '#c84a9a', glut=.7); schulterrosen(w, 1.0, lambda w, kn, c, d, r, **k: lotus(w, kn, c, d, r, '#ff7ab0', '#fff0f6'), 3); baender(w, '#ff9ac0', '#ffffff', .11, 1.0, .4); stab_blume(w, lambda w, kn, c, d, r, **k: lotus(w, kn, c, d, r, '#ff7ab0', '#fff4f8'), .14); zauber_blume(w, lambda w, kn, c, d, r, **k: lotus(w, kn, c, d, r, '#ff7ab0', '#fff4f8'), .12)
    gaeste(w, 7, lambda kn, o, i: kirschbluete(w, kn, o.c, (np.sin(i * 1.7), .6, np.cos(i * 1.7)), .055), R=.80, gr=.1, je=.13, hoch=.10, yy=(1.7, .7, 1.35, 1.0, 1.8, .5, 1.2))


@prunk('Sylva', 'Bernstein', 'Herbstfürstin', 'Sie lässt die Blätter fallen, damit der Wald träumen kann.', ('anmut', 'lauf', 'schwung', 'tanz', 'wirbel', 'anmut'), dict(boden='blatt', teil='ahorn', spur='ahorn', stoss='ahorn'), dict(A='#d8641c', D='#5a2414', B='#a82c1c', L='#ffc84a', G='#ffc02a', GH='#fff2b0'))
def _(w):
    p = w.p; rumpf(w, rocklang=.22, rockweit=1.10, umhang=.14); L_ = [('#a82c1c', '#ff7a2a'), ('#d8641c', '#ffd24a'), ('#c03a1c', '#ffa03a')]; grund_sylva(w, HR='#c0401c', iris='#e8a01c', c2='#ff8a3a', zopf_=True); geweih(w, '#6a3c24', '#e0a85a', 1.12, blaetter(w, 'Head', L_, .15, 4, zick=.35)); [w.teil(blatt3(kopfp(w, np.sin(a) * .21, .155, np.cos(a) * .21), (np.sin(a) * .8, .8, np.cos(a) * .8), (0, .4, 0), .14, .080, *L_[i % 3], 'spitz', 6, .2, .2, .04, 'halm', zick=.3), 'Head', rund=False) for i, a in enumerate(np.radians(np.arange(-165, 180, 24)))]
    schulterfedern(w, '#8a2414', ['#ff8a2a', '#ffc84a', '#d8441c'], .24, 4, form='spitz', br=.12); hochkragen(w, '#5a2414', '#d8641c', .28, .32); armschienen(w, '#8a4a24'); beinschienen(w, '#8a4a24'); stab_laterne(w); c = sp(w); w.knochen('Bahn', 'Spell', c); [w.teil(blatt3(c + V3(cos(a) * .09, -.10 + .035 * i, sin(a) * .09), (-sin(a), .5, cos(a)), (cos(a), .3, sin(a)), .13, .085, *L_[i % 3], 'spitz', 6, .2, .2, .04, 'halm', zick=.3), 'Bahn', None, lambda P, N, C: C * .35, rund=False) for i, a in enumerate(np.arange(7) * 2.2)]; w.teil(kugelteil(c, .050, '#ffffff', 18), 'Spell', glas(w, c, .050), leucht(w))
    gaeste(w, 9, lambda kn, o, i: w.teil(blatt3(o.v(0, -.5, 0), (np.sin(i), .6, np.cos(i)), (np.cos(i), .5, -np.sin(i)), .14, .095, *L_[i % 3], 'spitz', 6, .2, .3, .04, 'halm', zick=.32), kn, rund=False), R=.78, gr=.1, je=.16, hoch=.14, yy=[.5 + .15 * ((i * 4) % 9) for i in range(9)])


@prunk('Sylva', 'Eisblau', 'Winterhirschin', 'Der Schnee trägt ihre Spuren, aber nie ihr Geräusch.', ('anmut', 'gleiten', 'erhebung', 'pirouette', 'landung', 'anmut'), dict(boden='flocke', teil='flocke', spur='flocke', stoss='flocke', schiller=1), dict(A='#6ab8e8', D='#1c3a7a', B='#f0f8ff', L='#ffffff', G='#7af4ff', GH='#f0ffff', M='#c4d0e8', MH='#ffffff'), hoch=.05)
def _(w):
    p = w.p; rumpf(w, rocklang=.18, rockweit=1.12, umhang=.12, hand='#c8a898', stiefel='#a8bcd8', muster='flocke'); grund_sylva(w, HA='#d8b8a8', HR='#e8f0fa', iris='#4ac8ff', c2='#b8d4f4', zopf_=False, lang=.76); geweih(w, '#8ac8f0', '#f4ffff', 1.18, lambda q, d, j, s: w.teil(kris(a3(q) - a3(d) * .03, a3(q) + a3(d) * .11, .026, 5, p['G'], '#ffffff', .4, .6), 'Head', None, leucht(w, .7), rund=False), glut=True, eis=True); fellkragen(w, '#8ed0ee', '#4c96c8', 1.26, l=1.4); platten(w, 1, .15, c='#c4dcf4'); krone(w, 'kristall', 9, .14, y=.155); flockenrad(w, .56, .10); armschienen(w, '#c4dcf4'); beinschienen(w, '#c4dcf4'); stab_kralle(w, 4, .32, .032, .10, .08, '#f4ffff'); schwebkristall(w, sp(w), .060, .24, 7)
    gaeste(w, 6, lambda kn, o: flocke_(w, kn, o.c, o.d(1, .3, 0), .085), R=.82, gr=.1, je=.11, yy=(.6, 1.5, .9, 1.75, .7, 1.25))


@prunk('Sylva', 'Pflaume', 'Pilzhexe', 'Manche Pilze reden. Ihre singen.', ('stolz', 'huepf', 'stoss', 'tanz', 'aufstieg', 'frech'), dict(boden='gift', teil='spore', spur='spore', stoss='spore'), dict(A='#8a2c7a', D='#381238', B='#3a6a3a', L='#ffb07a', G='#ff8ae8', GH='#ffe8ff'))
def _(w):
    p = w.p; rumpf(w, rocklang=.26, rockweit=1.14, umhang=.20); grund_sylva(w, HR='#5a8a3a', iris='#ff7ad8', c2='#a8d85a', zopf_=True); pilzhut(w, .50, '#c0307a', '#fff0e0', hoch=.36, hell=.35); r = np.random.default_rng(4)
    def pilz(kn, q, d, gr, c): o = Ort(q, (0, 0, 1) if abs(d[1]) > .5 else (0, 1, 0), d, gr); w.teil(rohr([o.v(0, -.2, 0), o.v(.05, .4, 0), o.v(0, .8, 0)], lambda t: .16 * gr * (1.2 - .5 * t), 10, 'pilz', '#fff0dc'), kn); w.teil(o.m(dreh(spline([(.0, .62), (.40, .60), (.62, .66), (.60, .86), (.38, 1.10), (0, 1.20)], 4), 24, 'pilz', c, streu=0)), kn, lambda P, N, C: misch(C, '#fff4e4', maske(S3.zellen((P - o.c) / gr, 2.6, 3)[:, 0], .24, .18) * maske((P - o.c) @ o.A[:, 1], .68 * gr, .72 * gr)), lambda P, N, C: C * (.45 * maske((P - o.c) @ o.A[:, 1], .70 * gr, .60 * gr))[:, None])
    F = ('#e0407a', '#8a4ae0', '#ffa03a', '#3ab8a0'); sy = w.P['Arm1'][1]
    for s in (1, -1): [pilz(f'Arm{s}', V3(s * x * w.breit, sy + y, z), norm(V3(s * .5, 1, z * 3)), g, F[(j + (s > 0)) % 4]) for j, (x, y, z, g) in enumerate(((.24, .06, .04, .17), (.34, .04, -.05, .13), (.31, .03, .11, .10), (.20, .08, -.09, .11)))]
    hochkragen(w, '#381238', '#8a2c7a', .24, .30); phiolen(w, 6); s, ax, o = stab(w, c='#6a4a34', stoff='rinde'); [pilz('Staff', o.v(*q), norm(ax + o.d(*d)), g, F[j]) for j, (q, d, g) in enumerate((((0, .0, 0), (0, 0, 0), .26), ((.04, -.06, .02), (.9, 0, .2), .13), ((-.04, -.12, 0), (-1, 0, .2), .11), ((.02, -.20, .02), (.6, 0, .8), .09)))]; zauber_kessel(w); gaeste(w, 4, lambda kn, o, i: pilz(kn, o.c, V3(0, 1, 0), .16, F[i]), R=.80, gr=.1, je=.12, hoch=.12, yy=(1.5, .7, 1.2, .95))


@prunk('Sylva', 'Obsidian', 'Waldbrand', 'Der Wald brannte. Sie blieb stehen und lernte, zu brennen wie er.', ('wild', 'lauf', 'stampfer', 'bruellen', 'aufstieg', 'kampf'), dict(boden='lava', teil='funke', spur='lava', stoss='flamme'), dict(A='#2c2428', D='#140e10', B='#8a2414', L='#ff8a2a', G='#ff7a1c', GH='#ffe4a8', F='#d82008', M='#a8643a', MH='#ffb070'))
def _(w):
    p = w.p; rumpf(w, schulter=None, rocklang=.24, umhang=.16, hand='#4a2c24', stiefel='#241a1c'); grund_sylva(w, HA='#7a4a34', HR='#1c1214', iris='#ff9a2a', c2='#ff5a1c', zopf_=False, lang=.72); geweih(w, '#1c1418', '#ff7a2a', 1.18, lambda q, d, j, s: flammen(w, a3(q) + V3(0, .03, 0), 'Head', .15 if j % 2 else .19, .036, 5, (0, 1, 0), j), glut=True); schulterfels(w, '#1c1418', 1.0, True, .15); brustplatte(w, '#2c2024'); schulterfedern(w, '#241418', ['#ff6a1c', '#8a2414'], .20, 2, form='spitz', br=.10, auf=-.15); armschienen(w, '#2c2024', True); beinschienen(w, '#2c2024'); stab_kralle(w, 5, .34, .034, .11, .08, '#ff8a2a'); zauber_flamme(w, .32, .088)
    gaeste(w, 8, lambda kn, o, i: w.teil(blatt3(o.v(0, -.5, 0), (np.sin(i), .7, np.cos(i)), (np.cos(i), .5, -np.sin(i)), .13, .080, '#1c1418', '#ff7a1c', 'spitz', 6, .2, .3, .04, 'halm', zick=.3), kn, None, lambda P, N, C: C * .9 * (C[:, :1] > .12), rund=False), R=.78, gr=.1, je=.17, hoch=.16, yy=[.5 + .17 * ((i * 3) % 8) for i in range(8)])

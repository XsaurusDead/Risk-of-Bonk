from rezept import *
from rezept import _motiv, _stern3, _schulter, _flocke, _umachse
HA = '#e09a70'
FU = ((-.085, -.19, -.06),)
def rumpf(w, **k): koerper(w, **{**dict(taille=1.12, bauch=.74, rocklang=.17, rockweit=1.10, umhang=.16, muster='rune', hand='#5a3424', aermel=1.05, zipfel=2), **k})


@prunk('Brann', 'Smaragd', 'Tiefsee-Ingenieur', 'Am Grund des Meeres fand er eine Schmiede, die noch brannte.', ('stolz', 'stampf', 'stoss', 'tanz', 'landung', 'held'), dict(boden='wasser', teil='blase', spur='blase', stoss='blase'), dict(M='#c8963c', MH='#ffe0a0'), hand_=FU)
def _(w):
    p = w.p; rumpf(w, umhang=None, muster='welle'); grund_brann(w, zoepfe=False); taucherhelm(w, .365, '#b87a34'); platten(w, 2, .185, c='#a86a2c'); brustplatte(w, '#0c6a72'); rohre(w, 2); armschienen(w, '#a86a2c'); beinschienen(w, '#a86a2c'); phiolen(w, 4); stab_hammer(w, 'maschine', 1.05)
    zauber_kugel(w, .095, True, lambda c: koi(w, 'Spell', Ort(c, (1, 0, .3), (0, 1, 0), .085), '#ffb04a', '#ff5a3a')); gaeste(w, 7, lambda kn, o, i: w.teil(kugelteil(o.c, .030 + .016 * (i % 3), '#ffffff', 14), kn, glas(w, o.c, .030 + .016 * (i % 3)), leucht(w, .4)), R=.72, gr=.1, je=.10, hoch=.12, yy=(.5, 1.5, .9, 1.75, .7, 1.3, 1.1))


@prunk('Brann', 'Saphir', 'Sturmhammer', 'Wenn er zuschlägt, hört man es zwei Täler weiter donnern.', ('stolz', 'stampf', 'stampfer', 'bruellen', 'landung', 'held'), dict(boden='blitz', teil='blitz', spur='blitz', stoss='blitz'), dict(M='#c8b070', MH='#ffeeb8', B='#8a1c34'), hand_=FU)
def _(w):
    p = w.p; rumpf(w, schulter=None, umhang=.18); grund_brann(w, HR='#e8c04a', HD='#b8862a', iris='#4ad0ff'); fluegelhelm(w, '#9aa8cc', 1.10); fellkragen(w, '#8a6a50', '#6a4c38', 1.25, l=1.35); platten(w, 3, .175, c='#5a78b8'); brustplatte(w, '#5a78b8'); armschienen(w, '#5a78b8', True); beinschienen(w, '#5a78b8'); stab_hammer(w, 'blitz', 1.35)
    c = sp(w); w.knochen('Bahn', 'Spell', c); w.teil(kugelteil(c, .062, '#ffffff', 18), 'Spell', glas(w, c, .062), leucht(w)); r = np.random.default_rng(3)
    for i in range(7): a = i * TAU / 7; L = [c + V3(cos(a) * q, .10 * (q / .16) * np.sin(i * 1.9) + r.uniform(-.025, .025), sin(a) * q) for q in (.05, .085, .12, .16)]; w.teil(rohr(a3(L), lambda t: .0095 * (1 - .75 * t), 5, 'weiss', '#ffffff'), 'Bahn', None, leucht(w, 1.0))


@prunk('Brann', 'Glut', 'Schmelzmeister', 'Sein Bart brennt seit dem großen Guss. Löschen will er ihn nicht.', ('wild', 'stampf', 'stampfer', 'bruellen', 'aufstieg', 'kampf'), dict(boden='lava', teil='funke', spur='lava', stoss='flamme'), dict(A='#4a1c1c', D='#2a0c10', L='#ff9434', F='#e02808', G='#ff9a14', GH='#fff0a0'), hand_=FU)
def _(w):
    p = w.p; rumpf(w, schulter=None, umhang=None, muster='flamme'); grund_brann(w, HA='#c87850', HR='#ff7a1c', HD='#c82a08', glueht=True, iris='#ffc02a')
    for s in (1, -1): horn(w, 'Head', [kopfp(w, s * .19, .15, .02), kopfp(w, s * .32, .19, .04), kopfp(w, s * .40, .30, .06), kopfp(w, s * .34, .46, .10)], .060, '#2a1a20', '#ff8a2a', (.2,), glut=True)
    krone(w, 'flamme', 9, .22, y=.165); schulterfels(w, '#2a1c24', 1.0, True, .185); brustplatte(w, '#33222a'); armschienen(w, '#33222a'); beinschienen(w, '#33222a'); stab_hammer(w, 'amboss', 1.35); zauber_kessel(w); r = np.random.default_rng(3); sy = w.P['Arm1'][1]
    for i in range(7): w.teil(kris((.16 * np.sin(i * 1.9), sy - .30 + .06 * i, -.20), (.30 * np.sin(i * 1.9), sy - .12 + .11 * i, -.42 - .04 * (i % 2)), .062, 5, '#2a1c24', p['G'], .45, .8), 'Body', None, lambda P, N, C: lin(p['G']) * maske(C[:, 0] - C[:, 2], .10, .6)[:, None], rund=False)


@prunk('Brann', 'Onyx', 'Runenpanzer', 'Halb Zwerg, halb Festung. Die Runen halten zusammen, was der Hammer nicht schafft.', ('finster', 'stampf', 'stampfer', 'salut', 'landung', 'kampf'), dict(boden='runen', teil='rune', spur='runen', stoss='rune'), None, hand_=FU)
def _(w):
    p = w.p; rumpf(w, schulter=None, umhang=.18, taille=1.15); grund_brann(w, HR='#3a3048', HD='#241c30', iris='#c890ff'); fluegelhelm(w, '#4a4460', .0001 + .55)
    for s in (1, -1): horn(w, 'Head', [kopfp(w, s * .24, .13, 0), kopfp(w, s * .37, .16, .03), kopfp(w, s * .47, .27, .08), kopfp(w, s * .47, .42, .16)], .058, '#2a2438', '#e8dcff', (.18, .4))
    ru = lambda P, N, C: lin(p['G']) * (.55 * _motiv('rune', ((P[:, 2] * 7) % 1 - .5) * .14, ((P[:, 1] * 7) % 1 - .5) * .14, .050))[:, None]
    platten(w, 3, .21, c='#4a4460', stachel=.20, glut=ru); brustplatte(w, '#3c3650'); armschienen(w, '#3c3650', True); beinschienen(w, '#3c3650', True); rohre(w, 2); ketten(w); stab_hammer(w, 'blitz', 1.35); zauber_klingen(w, 6); runen(w, 8, .82, 1.0, .15)


@prunk('Brann', 'Perlmutt', 'Götterschmied', 'Die Götter tragen seine Arbeit. Den Rest trägt er selbst.', ('schwebt', 'flug', 'erhebung', 'schweben', 'schwebt', 'herrscher'), dict(boden='sonne', teil='funkgold', spur='stern', stoss='stern', schiller=1), dict(A='#f4ecff', D='#a8842c', B='#c02c8a', M='#e0a030', MH='#fff0b0', G='#ffd23a', GH='#fff8d0'), hoch=.12, hand_=FU)
def _(w):
    p = w.p; rumpf(w, schulter=None, umhang=.17, rocklang=.14); grund_brann(w, HR='#ffffff', HD='#d8d0e8', iris='#ffc83a'); fluegelhelm(w, p['MH'], 1.25); platten(w, 3, .185, c='#ffffff', edel=True); brustplatte(w, p['M'], '#ffffff'); armschienen(w, p['M']); beinschienen(w, p['M']); schwingen(w, 'klinge', 1.05, .75, glut=.9, lage=3, weit=16, farben=(p['A'], p['L'], '#ffffff', p['M'], p['MH'])); stab_hammer(w, 'gott', 1.35); zauber_klingen(w, 5)
    def hm(kn, o, i): w.teil(o.m(quader(1.0, .52, .50, 'metall', .10, None, p['MH']), (0, .35, 0)), kn, rund=False); w.teil(rohr([o.v(0, .1, 0), o.v(0, -.95, 0)], .07 * o.gr, 8, 'eiche', '#6a3a24'), kn); [w.edel(kn, o.v(0, .35, .26 * z), o.d(0, 0, z), o.d(0, 1, 0), .16 * o.gr, .20 * o.gr, .08 * o.gr) for z in (1, -1)]
    gaeste(w, 3, hm, R=.98, y=1.3, gr=.17, je=.16, yy=(1.5, .9, 1.25))

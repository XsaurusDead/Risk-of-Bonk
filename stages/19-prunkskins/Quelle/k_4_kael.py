from rezept import *
from rezept import _motiv, _stern3, _schulter, _flocke, _umachse

def rumpf(w, **k): koerper(w, **{**dict(taille=1.08, brust=0, rocklang=.34, rockweit=1.02, umhang=.30, muster='flamme', hand=farbe('#a8543a', .8), stiefel='#4a2622'), **k})


@prunk('Kael', 'Obsidian', 'Vulkanherz', 'In seiner Brust schlägt ein Berg, der noch nicht ausgebrochen ist.', ('wild', 'stampf', 'stampfer', 'bruellen', 'aufstieg', 'kampf'), dict(boden='lava', teil='funke', spur='lava', stoss='flamme'), dict(A='#2c2430', D='#140e16', B='#7a1a14', L='#ff7a2c', G='#ff7a1c', GH='#ffe0a0', F='#d81c08'))
def _(w):
    p = w.p; rumpf(w, schulter=None, umhang=.16, hand='#2a1c20'); grund_kael(w, HA='#6a3428', HR='#1a1014', iris='#ffb020'); lohe(w, '#ff5a10', '#ffd24a', 1.15, 1.0)
    for s in (1, -1): horn(w, 'Head', [kopfp(w, s * .15, .16, .06), kopfp(w, s * .28, .24, .04), kopfp(w, s * .40, .34, -.06), kopfp(w, s * .42, .50, -.10), kopfp(w, s * .34, .64, -.02)], .068, '#1c141c', '#ff8a2a', (.18,), glut=True)
    schulterfels(w, '#241a22', 1.0, True, .17); brustplatte(w, '#2c2028'); armschienen(w, '#2c2028', True); beinschienen(w, '#2c2028', True); stab_kralle(w, 4, .32, .036, .11, .085, '#ff8a2a'); zauber_flamme(w, .32, .090)
    gaeste(w, 6, lambda kn, o, i: w.teil(kris(o.v(0, -.45, 0), o.v(.1, .5, 0), .30 * o.gr, 5, '#2a1c24', p['G'], .45, .4), kn, None, lambda P, N, C: lin(p['G']) * maske(C[:, 0] - C[:, 2], .10, .6)[:, None], rund=False), R=.80, gr=.17, je=.14, yy=(.4, 1.2, .7, 1.6, .5, 1.0))


@prunk('Kael', 'Eisblau', 'Geisterfeuer', 'Seine Flammen sind kalt. Darin sieht man die, die vor ihm kamen.', ('finster', 'gleiten', 'drehung', 'schweben', 'aufstieg', 'finster'), dict(boden='schatten', teil='seele', spur='seele', stoss='seele'), dict(A='#27506e', D='#0e1e34', B='#123c5c', L='#8af0ff', G='#4af0ff', GH='#eaffff', F='#1a6ae0', M='#a8b4c8', MH='#f0f8ff'), hoch=.10)
def _(w):
    p = w.p; rumpf(w, schulter=None, umhang=.14, rocklang=.20, hand='#3a5a70', stiefel='#1e3448'); grund_kael(w, HA='#8ab0c4', HR='#e8f8ff', iris='#4af0ff', risse=False); lohe(w, '#2a9ae8', '#d8ffff', 1.25, 1.0); schulterschaedel(w, .21); ketten(w); hochkragen(w, p['D'], p['B'], .34, .32); armschienen(w, '#3a5068', True); brustplatte(w, '#1c3a54'); beinschienen(w, '#3a5068')
    baender(w, p['B'], p['L'], .15, 1.05, .45); stab_schaedel(w, .17); zauber_flamme(w, .32, .095, True); gaeste(w, 4, lambda kn, o: geistchen(w, kn, o, p['G']), R=.90, gr=.22, je=.15, yy=(1.6, .85, 1.35, 1.1))


@prunk('Kael', 'Jade', 'Nagafürst', 'Die Schlange auf seinen Schultern flüstert. Er hört zu.', ('finster', 'gleiten', 'schwung', 'tanz', 'wirbel', 'finster'), dict(boden='gift', teil='gift', spur='gift', stoss='gift'), dict(A='#1c6a48', D='#0c2c24', B='#8a6a14', L='#c0f05a', G='#a0ff4a', GH='#f0ffd0', M='#d0a030'))
def _(w):
    p = w.p; rumpf(w, muster='welle', umhang=.20, rocklang=.24); grund_kael(w, HA='#b8744a', HR='#142820', iris='#c8ff3a', risse=False, haar=False); nemes(w, '#1c6a48', '#d0a030', 'kobra', True); schuppenmantel(w, '#0e4030', p['A'], 3, .16, .12); platten(w, 2, .15, c='#1c6a48'); armschienen(w, '#1c6a48'); beinschienen(w, '#1c6a48'); schlange(w, r=.078, c0='#2a8a50', c1='#d8f07a', kopf_=schlangenkopf, mähne=False, beine=False, gr=.24)
    stab_kopf(w, lambda w, g, kn, o, a, b: schlangenkopf(w, g, kn, o, a, b), .17, c0='#d0a030', c1='#fff0a8'); zauber_kugel(w, .092); gaeste(w, 5, lambda kn, o: w.teil(kugelteil(o.c, .032, '#ffffff', 12), kn, glas(w, o.c, .032), leucht(w, .8)), R=.72, gr=.1, je=.16, yy=(.5, 1.4, .9, 1.7, .7))


@prunk('Kael', 'Amethyst', 'Abgrundfürst', 'Er hat den Abgrund besiegt und dann entschieden, zu bleiben.', ('finster', 'flug', 'drehung', 'bruellen', 'landung', 'herrscher'), dict(boden='schatten', teil='schatten', spur='schatten', stoss='schatten'), dict(A='#4a2478', D='#1c0c34', B='#2c0e58', L='#d08aff', G='#e05aff', GH='#ffe0ff', F='#8a1ae0'), hoch=.06)
def _(w):
    p = w.p; rumpf(w, schulter=None, umhang=None, rocklang=.24, hand='#4a2050', stiefel='#24103a'); grund_kael(w, HA='#7a4a8a', HR='#1c1028', iris='#ff7aff'); [horn(w, 'Head', [kopfp(w, s * .14, .16, .06), kopfp(w, s * .26, .30, .02), kopfp(w, s * .30, .46, -.10), kopfp(w, s * .22, .60, -.24), kopfp(w, s * .12, .64, -.40)], .070, '#241430', '#e8a0ff', (.16, .42), glut=True) for s in (1, -1)]
    platten(w, 3, .19, c='#3a1c60', stachel=.22); haeute(w, 1.10, .75, '#1c0c34', '#6a1ab0', p['G'], glut=.6, je=.8); brustplatte(w, '#3a1c60'); armschienen(w, '#3a1c60', True); beinschienen(w, '#3a1c60', True)
    schweif(w, [(0, .62, -.16), (.05, .46, -.36), (-.08, .28, -.58), (-.30, .20, -.74), (-.55, .30, -.72), (-.72, .52, -.56)], .070, '#3a1c60', '#b05aff', quaste=lambda kn, q, d: w.teil(blatt3(q - d * .02, d, (0, 1, .2), .24, .17, '#6a1ab0', p['G'], 'keil', 6, .2, 0, .10, 'knochen'), kn, None, lambda P, N, C: C * .6, rund=False)); stab_sense(w, .62); zauber_kopf(w, lambda w, kn, o: auge_ball(w, kn, o), .13)


@prunk('Kael', 'Elfenbein', 'Drachenkaiser', 'Vor ihm verneigen sich selbst die, die Berge fressen.', ('stolz', 'stampf', 'erhebung', 'bruellen', 'landung', 'herrscher'), dict(boden='sonne', teil='funkgold', spur='flamme', stoss='stern', schiller=1), dict(A='#f4e4c0', D='#7a2418', B='#a81c24', L='#ffd24a', G='#ffb82a', GH='#fff4c8', M='#e0a02c', MH='#ffecA0'.lower()), hoch=.04)
def _(w):
    p = w.p; rumpf(w, schulter=None, umhang=.10, rocklang=.24, hand='#8a4a30'); grund_kael(w, HR='#3a1c18', iris='#ffc030', risse=False); krone(w, 'flamme', 9, .22, y=.165); [horn(w, 'Head', [kopfp(w, s * .16, .15, -.02), kopfp(w, s * .30, .22, -.12), kopfp(w, s * .38, .36, -.26), kopfp(w, s * .36, .54, -.32)], .062, '#c88a2c', '#fff8e0', (.18, .45)) for s in (1, -1)]
    platten(w, 3, .20, c='#fff4dc', stachel=.18); schulterdrachen(w, .19, '#f4e4c0', '#e0a02c'); brustplatte(w, '#fff4dc'); armschienen(w, '#fff4dc', True); beinschienen(w, '#fff4dc'); haeute(w, 1.12, .72, '#c83c24', '#ffae3a', p['G'], glut=.45, je=.75); schweif(w, [(0, .62, -.16), (-.04, .46, -.40), (.10, .26, -.64), (.34, .16, -.80), (.60, .22, -.76), (.80, .42, -.60)], .085, '#f4e4c0', '#e0a02c', quaste=lambda kn, q, d: flammen(w, q, kn, .22, .055, 7, d, 1)); stab_kopf(w, drachenkopf, .20, c0='#f4e4c0', c1='#e0a02c'); zauber_flamme(w, .32, .088)

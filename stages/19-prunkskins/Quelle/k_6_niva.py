from rezept import *
from rezept import _motiv, _stern3, _schulter, _flocke, _umachse

def rumpf(w, **k): koerper(w, **{**dict(taille=.88, brust=.72, rocklang=.22, rockweit=1.06, umhang=.20, muster='flocke', hand=farbe(w.p['D'], 1.1), stiefel='#4a4470'), **k})
HN = '#f6d2c2'


@prunk('Niva', 'Saphir', 'Schneeflockenprinzessin', 'Keine Flocke gleicht der anderen, und jede kennt ihren Namen.', ('anmut', 'gleiten', 'erhebung', 'pirouette', 'schwebt', 'anmut'), dict(boden='flocke', teil='flocke', spur='flocke', stoss='flocke', schiller=1), dict(A='#5a9af0', D='#1c3a8a', B='#e8f4ff', L='#ffffff', M='#c8d4ec', MH='#ffffff'), hoch=.05)
def _(w):
    p = w.p; rumpf(w, rocklang=.08, rockweit=1.20, umhang=.06, hand='#e8f0ff', stiefel='#a8c0e8'); grund_niva(w, HW='#f4faff', c2='#a8d0ff', lang=.86); krone(w, 'kristall', 15, .30, zack=(1, .55)); fellkragen(w, '#9cc4f4', '#5c92dc', 1.18, l=1.2); flockenrad(w, .70, .20); platten(w, 1, .14, c='#a8d0ff'); stab_ring(w, lambda kn, c, o: flocke_(w, kn, c, o.A[:, 2], .085), .14, 6); zauber_kugel(w, .092); baender(w, '#a8d0ff', '#ffffff', .12, 1.0, .4)
    gaeste(w, 6, lambda kn, o: flocke_(w, kn, o.c, o.d(1, .2, 0), o.gr * .5), R=.82, gr=.19, je=.11, yy=(.6, 1.5, .9, 1.75, .7, 1.25))


@prunk('Niva', 'Sakura', 'Schneehase', 'Flauschig, flink und mit einer Vorliebe für Mohrrüben.', ('stolz', 'huepf', 'drehung', 'tanz', 'landung', 'frech'), dict(boden='bluete', teil='herz', spur='pfote', stoss='herz'), dict(A='#ff9ac0', D='#b04a7a', B='#fff4f8', L='#ffffff'))
def _(w):
    p = w.p; rumpf(w, rocklang=.26, rockweit=1.16, umhang=.26, hand='#ffffff', stiefel='#fff0f6', aermel=1.05); grund_niva(w, HW='#fff4fa', c2='#ffc0dc', iris='#ff5a9a', lang=.60); hasenkapuze(w); fellkragen(w, '#ffffff', '#ffe0ee', 1.15, l=1.1); schleife(w, 'Body', V3(0, w.P['Arm1'][1] - .02, .235), .10, '#ff5a9a'); w.teil(kugelteil((0, .62, -.34), (.10, .10, .09), '#ffffff', 22, 'weiss'), 'Body', lambda P, N, C: C * (.93 + .07 * S3.nz(P, 40, 3, 2))[:, None])
    s, ax, o = stab(w, c='#c8784a'); K = w.knochen('Stern', 'Staff', o.v(0, .16, 0)); w.teil(o.m(dreh(spline([(0, -.02), (.030, .02), (.062, .14), (.080, .24), (.062, .30), (0, .31)], 5), 24, 'weiss', '#ff8a2a', streu=0)), K, lambda P, N, C: C * (.86 + .14 * np.sign(np.sin(((P - o.c) @ ax) * 130)))[:, None]); [w.teil(blatt3(o.v(0, .30, 0), o.d(np.sin(a) * .5, 1, np.cos(a) * .5), o.d(np.sin(a), 0, np.cos(a)), .20, .055, '#3a9a4a', '#a8f06a', 'spitz', 6, .2, .4, .04, 'halm', zick=.2), K, rund=False) for a in np.arange(5) * TAU / 5]; schleife(w, K, o.v(0, .04, .05), .062, '#ff5a9a'); zauber_herz(w, .11)
    def hase(kn, o): g = w.g('haeschen', 'fell', anteil=1.0, vox=.0072, k=.010, amp=.5, mass=.35); o.ei(g, kn, (0, -.05, -.15), (.42, .40, .50), '#ffffff', k=.05); o.ei(g, kn, (0, .30, .34), (.33, .31, .32), '#ffffff', k=.04); [g.kette(kn, [(*o.v(s * .12, .52, .28), .085 * o.gr), (*o.v(s * .20, .90, .14), .10 * o.gr), (*o.v(s * .24, 1.18, -.02), .05 * o.gr)], '#fff4fa', k=.02) for s in (1, -1)]; o.ei(g, kn, (0, .02, -.66), (.17, .17, .17), '#ffffff', k=.02); [o.ei(g, kn, (s * .20, -.34, .22), (.13, .10, .20), '#ffffff', k=.03) for s in (1, -1)]; [auge_(w, kn, o, s * .19, .36, .55, .070, '#4a1c34') for s in (1, -1)]; w.teil(kugelteil(o.v(0, .25, .66), .045 * o.gr, '#ff6a9a', 8), kn)
    gaeste(w, 3, hase, R=.84, gr=.20, je=.17, hoch=.12, yy=(.55, 1.45, .95))


@prunk('Niva', 'Granat', 'Winterrose', 'Die rote Königin des Winters. Ihre Rosen blühen nur im Frost.', ('stolz', 'gleiten', 'schwung', 'salut', 'wirbel', 'herrscher'), dict(boden='rose', teil='rosenblatt', spur='rosenblatt', stoss='rosenblatt'), dict(A='#c01838', D='#4a0c20', B='#1c1420', L='#ff8a9a', G='#ff4a6a', GH='#ffe0e4', M='#c8b0b8', MH='#ffffff'))
def _(w):
    p = w.p; rumpf(w, rocklang=.08, rockweit=1.18, umhang=.08, hand='#2a1420', stiefel='#3a1424'); grund_niva(w, HA='#fae0d8', HW='#ffffff', c2='#f0c8d0', iris='#e83a5a', lang=.80, lippe='#c01838'); krone(w, 'dorn', 11, .22); [rose(w, 'Head', kopfp(w, np.sin(a) * .215, .15, np.cos(a) * .215), (np.sin(a), .6, np.cos(a)), .070 if abs(a) > .2 else .085, '#8a0c24', '#ff5a6a') for a in np.radians([-150, -95, -48, 0, 48, 95, 150])]; hochkragen(w, '#1c1420', '#c01838', .44, .40); schulterrosen(w, 1.15, None, 3); platten(w, 1, .14, c='#3a1424'); brustplatte(w, '#7a1028'); stab_blume(w, rose, .15); zauber_blume(w, rose, .12)
    gaeste(w, 6, lambda kn, o, i: rose(w, kn, o.c, (np.sin(i), .8, np.cos(i)), .062, '#8a0c24', '#ff6a7a', blaetter=False), R=.78, gr=.1, je=.12, yy=(.6, 1.4, .9, 1.7, .75, 1.2))


@prunk('Niva', 'Onyx', 'Spinnenkönigin', 'Sie webt keine Kleider. Sie webt Schicksale.', ('finster', 'flug', 'erhebung', 'schweben', 'aufstieg', 'finster'), dict(boden='netz', teil='schatten', spur='netz', stoss='netz'), dict(A='#2c2244', D='#120c1e', B='#4a1c7a', L='#d8b8ff', G='#e04aff', GH='#ffd8ff', M='#a8a0c0'), hoch=.16)
def _(w):
    p = w.p; rumpf(w, rocklang=.12, rockweit=1.08, umhang=.14, muster='mond', hand='#1c1428', stiefel='#1c1428'); grund_niva(w, HA='#d8d0ec', HW='#f0eaff', c2='#8a70c0', iris='#ff4aff', lang=.80, lippe='#7a1ca0'); krone(w, 'dorn', 13, .28, zack=(1, .6)); spinnenbeine(w, '#1c1428', '#8a5ae0', 1.05); netz(w, .74, .20); platten(w, 2, .16, c='#2c2244', stachel=.18); armschienen(w, '#2c2244', True); brustplatte(w, '#2c2244'); hochkragen(w, '#120c1e', '#4a1c7a', .32, .32)
    [w.teil(kugelteil(kopfp(w, x, y, .205 - abs(x) * .3), r, '#ff6aff', 10), 'Head', None, leucht(w, .9)) for x, y, r in ((.045, .115, .013), (-.045, .115, .013), (.080, .135, .010), (-.080, .135, .010))]; stab_ring(w, lambda kn, c, o: w.teil(kugelteil(c, .062, '#ffffff', 18), kn, glas(w, c, .062), leucht(w)), .14, 8, 0); zauber_kopf(w, lambda w, kn, o: spinne(w, kn, o), .13); gaeste(w, 3, lambda kn, o: spinne(w, kn, o), R=.86, gr=.13, je=.10, hoch=.16, yy=(1.6, 1.0, 1.35))


@prunk('Niva', 'Smaragd', 'Nordlicht-Walküre', 'Wenn der Himmel tanzt, reitet sie mit.', ('stolz', 'flug', 'schwung', 'bruellen', 'landung', 'held'), dict(boden='runen', teil='flocke', spur='nordlicht', stoss='splitter', schiller=1), dict(A='#1ca89a', D='#123a5a', B='#1c4a8a', L='#a8ffe0', G='#5affc0', GH='#e8fff8', M='#c8d8e8', MH='#ffffff'), hoch=.08)
def _(w):
    p = w.p; rumpf(w, schulter=None, rocklang=.24, umhang=.10); grund_niva(w, HW='#fff0c8', c2='#ffd88a', iris='#3affb0', lang=.82); fluegelhelm(w, '#d8e8f4', 1.15); platten(w, 3, .16, c='#c8dcec'); fellkragen(w, '#e8f4ff', '#b8d0e8', 1.0); brustplatte(w, '#c8dcec'); armschienen(w, '#c8dcec'); beinschienen(w, '#c8dcec'); schwingen(w, 'kristall', 1.12, .80, farben=('#1c7a9a', '#c8fff0', '#2ab8a0', p['M'], p['MH']), n=(10, 9, 5), glut=.8, weit=22); dreizack(w, '#5affc0', gr=1.1) if False else stab_kralle(w, 3, .34, .030, .09, .075); zauber_klingen(w, 6); runen(w, 6, .78, 1.05, .13)

import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from reel import *
BPM = 174; B = 60 / BPM; NB = 46; f = 'space-grotesk-700'
Z = [('e1_pilz', 'mushroom ring'), ('e1_dornen', 'thorn vines'), ('e1_raben', 'raven swarm'), ('e1_kette', 'chain lightning'), ('e1_sturm', 'cyclone'), ('e1_welt', 'world tree')]
W = {'e1_pilz': (30, 78), 'e1_dornen': (30, 78), 'e1_raben': (30, 82), 'e1_kette': (28, 60), 'e1_sturm': (30, 86), 'e1_welt': (40, 110)}
def stueck(): return G.dnb(NB, BPM, 'e', 195, 'moll', (0, 5, 2, 6), 4, 40)
def reel():
    R = Reel(19, NB * B, look='satt', glut=.07, vig=.8)
    k = [(0, 4, 'h1_ranken', 24, 60)]
    for i, (n, _) in enumerate(Z): t = 4 + i * 6; k += [(t, t + 1.5, n, 4, 26, dict(u='whip')), (t + 1.5, t + 6, n, *W[n], dict(s=24))]
    k.append((40, NB, 'e1_welt', 60, 120, dict(s=24))); kette(R, B, k)
    R.text('you get ONE', 0, 4 * B, 320, f=f, g=124, sp=-3, art='cut', aus=0)
    for i, (_, t) in enumerate(Z): a = 4 + i * 6; R.text(f'{i + 1}/ {t}', a * B, (a + 6) * B, 320, f=f, g=92, sp=-3, art='pop', ein=.12, aus=.04)
    R.ende(40.4 * B, y=930, dunkel=.55, f=f, g=128, sp=-3)
    R.fuer('t', wort={'you get ONE': 'you only get ONE spell'}, ende=dict(frage='which number?'))
    R.fuer('y', wort={'you get ONE': 'pick ONE spell'}, stil=dict(betont=('one', '1/', '2/', '3/', '4/', '5/', '6/')), ende=dict(knopf='COMMENT YOUR NUMBER'))
    R.cover = 8 * B; return R
if __name__ == '__main__': los('s19', reel, stueck)

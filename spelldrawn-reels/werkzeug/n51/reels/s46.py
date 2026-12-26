import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from reel import *
BPM = 86; B = 60 / BPM; NB = 21; f = 'inter-tight-700'
Z = [('do not pet the statues', 'w4g_auge', 0, 50), ('the mushrooms do not want hugs', 'g_koenigin', 60, 110), ('if the sand moves, so should you', 'd_mumie', 20, 74), ('the pig has right of way', 'w1k_kampf', 30, 84), ('look where you are flying', 'd_loop', 20, 80), ('the cat is not a boss (yet)', 'h_katze2', 0, 50)]
def stueck(): return G.lofi(NB, BPM, 'e', 461, 'dur', (0, 5, 3, 4), 0, 18)
def reel():
    R = Reel(46, NB * B, look='satt', glut=.06, vig=.8); k = []
    for i, (_, n, a, b) in enumerate(Z): k.append((i * 3, i * 3 + 3, n, a, b, dict(u='schwarz') if i else {}))
    k.append((18, NB, 'd_crew', 30, 90)); kette(R, B, k)
    R.text('loading screen tips', 0, 18 * B, 300, f=f, g=50, art='cut', aus=.05, farb=(255, 222, 150)); [R.text(t, i * 3 * B, (i * 3 + 3) * B, 395, f=f, g=72, sp=-1, art='cut' if i == 0 else 'fade', ein=.2, aus=.08) for i, (t, *_r) in enumerate(Z)]
    R.ende(18.3 * B, y=930, dunkel=.5, f='inter-tight-900', g=128, sp=-4)
    R.fuer('t', wort={'loading screen tips': 'loading screen tips we actually need'}, ende=dict(frage='add your own tip')); R.fuer('y', stil=dict(betont=('not', 'moves', 'pig', 'flying', 'cat')), ende=dict(knopf='LIKE FOR MORE TIPS')); R.cover = 1 * B; return R
if __name__ == '__main__': los('s46', reel, stueck)

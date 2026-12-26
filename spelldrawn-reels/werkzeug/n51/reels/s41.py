import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from reel import *
BPM = 140; B = 60 / BPM; NB = 34; f = 'syne-800'
Z = ['o1_burg', 'o2_kloster', 'o3_dom', 'd_kolosse', 'o5_halle', 'h_kuppel', 'o1_see', 'o2_fall', 'd_oase', 'm3_hin', 'o1_aqua', 'o2_turm', 'd_flotte', 'm5_hin']
def stueck(): return G.techno(NB, BPM, 'a', 411, 'moll', (0, 5, 3, 6), 2, 30)
def reel():
    R = Reel(41, NB * B, look='satt', glut=.07, vig=.7)
    kette(R, B, [(i * 2 + 2 * (i > 0) * 0, i * 2 + 2, n, 0, 40, dict(z=(1.0, 1.9), u='zoom' if i else None) if i else dict(z=(1.0, 1.9))) for i, n in enumerate(Z)] + [(28, NB, 'o1_burg', 0, 43, dict(z=(1.0, 1.25), u='zoom'))])
    R.text('do not blink', 0, 3.8 * B, 330, f=f, g=120, sp=-3, art='cut', aus=.05); R.text('how many places?', 12 * B, 18 * B, 330, f=f, g=96, sp=-3, art='pop', ein=.14, aus=.05)
    R.ende(28.3 * B, y=930, dunkel=.45, f=f, g=120, sp=-3); R.fuer('t', ende=dict(frage='how many did you count?')); R.fuer('y', stil=dict(betont=('not', 'blink', 'many')), ende=dict(knopf='COMMENT YOUR COUNT')); R.cover = 6.6 * B; return R
if __name__ == '__main__': los('s41', reel, stueck)

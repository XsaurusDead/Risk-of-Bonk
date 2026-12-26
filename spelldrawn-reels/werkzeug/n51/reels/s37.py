import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from reel import *
BPM = 128; B = 60 / BPM; NB = 34; f = 'big-shoulders-display-900'
M = [4, 1, 2, 3, 5]
def stueck():
    S = G.house(NB, BPM, 'd', 373, 'moll', (0, 5, 3, 6), 4, 30, afro=False); [S.setz('gross', b, X.einschlag(.9, 40), .5) for b in (4, 8, 12, 16, 20)]; return S
def reel():
    R = Reel(37, NB * B, look='satt', glut=.06, vig=.7)
    k = [(0, 4, 'm4_hin', 0, 30)] + [(4 * (i + 1), 4 * (i + 2), f'm{n}_hin', 30, 62, dict(z=(1.06, 1.0))) for i, n in enumerate(M[1:])]
    k += [(20 + i * 1.0, 21 + i * 1.0, f'm{M[i % 5]}_vor', 20 + 4 * i, 30 + 4 * i, dict(z=(1.05, 1.0))) for i in range(10)] + [(30, NB, 'm4_hin', 40, 76)]
    kette(R, B, k)
    R.text('same broom', 0, 4 * B, 320, f=f, g=150, art='cut', aus=0); [R.text(t, 4 * (i + 1) * B, 4 * (i + 2) * B, 320, f=f, g=150, art='pop', ein=.12, aus=.04) for i, t in enumerate(('meadow', 'winter', 'underground', 'hell'))]
    R.text('5 worlds', 20 * B, 30 * B, 320, f=f, g=190, art='pop', ein=.12, aus=.04); R.ende(30.4 * B, y=930, dunkel=.55, f=f, g=170)
    R.fuer('t', wort={'same broom': 'one broom', '5 worlds': 'where are you going first?'}, ende=dict(frage='where first?'))
    R.fuer('y', wort={'same broom': '1 broom, 5 worlds'}, stil=dict(betont=('5', 'worlds', 'meadow', 'winter', 'underground', 'hell')), ende=dict(knopf='COMMENT YOUR WORLD'))
    R.cover = 9 * B; return R
if __name__ == '__main__': los('s37', reel, stueck)

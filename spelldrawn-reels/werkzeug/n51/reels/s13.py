import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from reel import *
BPM = 150; B = 60 / BPM; NB = 34; f = 'big-shoulders-display-900'
def stueck():
    S = G.trap(NB, BPM, 'b', 133, 'hm', (0, 5, 3, 4), 6, 28, inst='pluck'); [S.setz('sfx', b, X.holz(.4, 150), .7) for b in (2, 3, 4, 4.5, 5, 5.5)]; [S.setz('sfx', b, X.klick(900), 1) for b in (10, 18)]; return S
def reel():
    R = Reel(13, NB * B, look='satt', glut=.05, vig=.8)
    kette(R, B, [(0, 6, 'h1_ranken', 0, 40, dict(z=(1.06, 1.0))), (6, 10, 'h1_ranken', 40, 60, dict(s=24)), (10, 14, 'h1_ranken', 60, 60.4, dict(z=(1.04, 1.16))), (14, 18, 'h1_schlange', 10, 57, dict(u='whip', s=14)), (18, 22, 'h1_schlange', 57, 57.4, dict(z=(1.04, 1.16))), (22, 25, 'e1_dornen', 30, 86, dict(u='zoom', s=20)), (25, 28, 'e1_sturm', 40, 90, dict(s=24)), (28, NB, 'e1_sturm', 70, 98, dict(s=26))])
    R.text('day 1: found a nice meadow', 0, 6 * B, 330, f=f, g=96, art='cut', aus=0)
    R.text('MIKE', 0, 0.01, 300, f=f, g=10) if 0 else None
    R.text('not a bush', 10 * B, 14 * B, 300, f=f, g=150, art='pop', ein=.12, aus=.04); R.text('also not a bush', 18 * B, 22 * B, 300, f=f, g=140, art='pop', ein=.12, aus=.04); R.text('ok our turn', 22 * B, 25 * B, 300, f=f, g=140, art='pop', ein=.12, aus=.04)
    R.ende(28.4 * B, y=930, dunkel=.55, f=f, g=170)
    R.fuer('t', wort={'day 1: found a nice meadow': 'day 1: nice meadow', 'ok our turn': 'our turn'}, ende=dict(frage='day 2 is cancelled'))
    R.fuer('y', wort={'day 1: found a nice meadow': 'day 1: nice meadow'}, stil=dict(betont=('day 1', 'not', 'our turn')), ende=dict(knopf='LIKE FOR DAY 2'))
    R.cover = 11 * B; return R
if __name__ == '__main__': los('s13', reel, stueck)

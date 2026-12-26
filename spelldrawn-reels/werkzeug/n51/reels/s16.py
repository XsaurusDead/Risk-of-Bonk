import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from reel import *
BPM = 90; B = 60 / BPM; NB = 21; f = 'inter-tight-800'
def stueck():
    S = G.wave_(NB * 1, BPM, 'a', 162, 'moll', (0, 5, 3, 4), 6, 18); [S.setz('sfx', b, X.klick(700), .8) for b in (6, 7, 8, 9, 10)]; S.setz('gross', 11, X.glanz(880, 9, 1.8), .8); return S
def reel():
    R = Reel(16, NB * B, look='warm', glut=.08, vig=.7)
    kette(R, B, [(0, 2, 'r1_koop', 0, 18), (2, 6, 'r1_koop', 18, 70), (6, 11, 'r1_koop', 70, 140, dict(z=(1.0, 1.25), oy=.5)), (11, 15, 'r1_koop', 140, 199, dict(s=22)), (15, 18, 'r2_koop', 130, 180, dict(u='zoom')), (18, NB, 'm1_crew', 40, 80)])
    for a, b, t in ((0, 2, 'your friend is down'), (2, 6, 'step 1'), (6, 11, 'step 2'), (11, 15, 'step 3')): R.text(t, a * B, b * B, 310, f=f, g=96, sp=-2, art='cut' if a == 0 else 'pop', ein=.14, aus=.04 if a else 0)
    for a, b, t in ((2, 6, 'run to them'), (6, 11, 'stay in the circle'), (11, 15, 'never let them forget it'), (15, 18, 'works with 4 players')): R.text(t, a * B, b * B, 420, f=f, g=78, sp=-2, art='pop', ein=.14, aus=.04)
    for i in range(3): R.text(str(3 - i), (6 + i * 1.67) * B, (6 + (i + 1) * 1.67) * B, 1240, f=f, g=220, art='pop', ein=.12, aus=.04, farb=(255, 226, 140))
    R.ende(18.3 * B, y=930, dunkel=.55, f=f, g=128, sp=-3)
    R.fuer('t', wort={'your friend is down': 'how to save your friend in 3 seconds'}, ende=dict(frage='tag the one who always dies first'))
    R.fuer('y', stil=dict(betont=('step 1', 'step 2', 'step 3', '3', '2', '1')), ende=dict(knopf='SEND THIS TO YOUR SQUAD'))
    R.cover = 9 * B; return R
if __name__ == '__main__': los('s16', reel, stueck)

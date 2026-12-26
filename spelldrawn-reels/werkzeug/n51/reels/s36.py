import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from reel import *
BPM = 106; B = 60 / BPM; NB = 27; f = 'archivo-black-400'
Z = [('h_b1', 'would pet'), ('h_b2', 'would pet, gloves on'), ('h_b3', 'no'), ('h_b4', 'absolutely not'), ('h_b5', 'he pets me')]
def stueck():
    S = G.ukg(NB, BPM + 20 if 0 else BPM, 'g', 362, 'dur', (0, 3, 1, 4), 3, 24); S.setz('sfx', .6, X.glanz(880, 9, 1.4), .4); return S
def reel():
    R = Reel(36, NB * B, look='satt', glut=.06, vig=.7)
    k = [(0, 3, 'h_museum', 0, 50)] + [(3 + i * 4.2, 7.2 + i * 4.2, n, 0, 79, dict(u=('whip', 'whipl')[i % 2], s=8)) for i, (n, _) in enumerate(Z)] + [(24, NB, 'h_museum', 40, 83)]; kette(R, B, k)
    R.text('museum of monsters', 0, 3 * B, 330, f=f, g=84, sp=-2, art='cut', aus=0); R.text('would you pet it?', 1 * B, 3 * B, 440, f=f, g=84, sp=-2, art='pop', ein=.14, aus=0)
    [R.text(t, (4.4 + i * 4.2) * B, (7.2 + i * 4.2) * B, 330, f=f, g=96 if len(t) < 14 else 76, sp=-2, art='pop', ein=.12, aus=.04) for i, (_, t) in enumerate(Z)]
    R.ende(24.3 * B, y=930, dunkel=.5, f=f, g=108); R.fuer('t', wort={'museum of monsters': 'would you pet it?', 'would you pet it?': 'museum edition'}, ende=dict(frage='which one gets the pets?')); R.fuer('y', stil=dict(betont=('pet', 'no', 'not', 'he')), ende=dict(knopf='LIKE IF YOU PET ALL 5')); R.cover = 5.5 * B; return R
if __name__ == '__main__': los('s36', reel, stueck)

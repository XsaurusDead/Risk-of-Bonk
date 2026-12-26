import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from reel import *
BPM = 148; B = 60 / BPM; NB = 37; f = 'archivo-black-400'
Z = [('grassland', 'h1_ranken', 18, 60), ('desert', 'd_mumie', 20, 80), ('ice', 'h2_eis', 16, 58), ('mine', 'h3_kumpel', 20, 80), ('hell', 'h5_imp', 20, 80)]
def stueck():
    S = G.hard(NB, BPM, 'e', 492, 'phr', (0, 1, 0, 5), 3, 33); [S.setz('sfx', 3 + i * 6, X.stein(1.0), .8) for i in range(5)]; return S
def reel():
    R = Reel(49, NB * B, look='satt', glut=.05, vig=.85); k = [(0, 3, 'o1_see', 0, 40)]
    for i, (_, n, a, b) in enumerate(Z): t = 3 + i * 6; k += [(t, t + 3, n, a, a + 26, dict(u='whip')), (t + 3, t + 6, n, a + 26, b, dict(s=26, z=(1.15, 1.25)))]
    k.append((33, NB, 'm1_vor', 10, 70)); kette(R, B, k); R.text('every world says hi', 0, 3 * B, 330, f=f, g=92, sp=-2, art='cut', aus=0); R.text('differently', 1 * B, 3 * B, 440, f=f, g=92, sp=-2, art='pop', ein=.12, aus=0)
    [R.text(t, (3 + i * 6) * B, (9 + i * 6) * B, 330, f=f, g=140, sp=-3, art='pop', ein=.12, aus=.04) for i, (t, *_r) in enumerate(Z)]; R.ende(33.3 * B, y=930, dunkel=.5, f=f, g=108)
    R.fuer('t', wort={'every world says hi': 'how every world says hi', 'differently': ''} if 0 else {'every world says hi': 'how each world', 'differently': 'says hello'}, ende=dict(frage='rudest one?')); R.fuer('y', stil=dict(betont=('hi', 'grassland', 'desert', 'ice', 'mine', 'hell')), ende=dict(knopf='WHICH IS THE RUDEST?')); R.cover = 6.5 * B; return R
if __name__ == '__main__': los('s49', reel, stueck)

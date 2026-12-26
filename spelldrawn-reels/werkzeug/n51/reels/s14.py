import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from reel import *
BPM = 128; B = 60 / BPM; NB = 30; f = 'archivo-black-400'
def stueck():
    S = G.house(NB, BPM, 'e', 142, 'phr', (0, 1, 0, 5), 6, 24, afro=False); [S.setz('sfx', b, X.schritt('sand'), 1.2) for b in np.arange(1, 5.6, .5)]; S.setz('gross', 6, X.grollen(1.2, 50), .8); return S
def reel():
    R = Reel(14, NB * B, look='satt', glut=.05, vig=.75)
    kette(R, B, [(0, 3, 'w1k_auge', 0, 56), (3, 6, 'w1k_boss', 0, 32), (6, 10, 'w1k_boss', 32, 96, dict(s=28)), (10, 14, 'w1k_kampf', 4, 44, dict(u='whip', s=16)), (14, 18, 'w1k_kampf', 44, 82, dict(s=16)), (18, 21, 'w1k_kampf', 82, 112, dict(s=16)), (21, 24, 'w1k_kampf', 112, 148, dict(s=20)), (24, NB, 'w1k_auge', 20, 59, dict(s=24))])
    R.text('rate his entrance', 0, 6 * B, 310, f=f, g=96, sp=-2, art='cut', aus=0); R.text('1 to 10', 3 * B, 6 * B, 430, f=f, g=96, sp=-2, art='pop', ein=.15, aus=0)
    for a, t in ((6, 'scream 9/10'), (10, 'speed 8/10'), (14, 'manners 0/10'), (18, 'haircut 11/10')): R.text(t, a * B, (a + (4 if a < 18 else 6)) * B, 330, f=f, g=104, sp=-2, art='pop', ein=.15, aus=.05)
    R.ende(24.4 * B, y=930, dunkel=.55, f=f, g=108)
    R.fuer('t', wort={'rate his entrance': 'rate the pig', '1 to 10': '1 to 10'}, ende=dict(frage='your score?'))
    R.fuer('y', stil=dict(betont=('9/10', '8/10', '0/10', '11/10', '1 to 10')), ende=dict(knopf='COMMENT YOUR SCORE'))
    R.cover = 7.5 * B; return R
if __name__ == '__main__': los('s14', reel, stueck)

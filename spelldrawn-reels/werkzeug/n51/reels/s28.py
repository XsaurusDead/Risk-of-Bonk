import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from reel import *
BPM = 155; B = 60 / BPM; NB = 38; f = 'inter-tight-900'
def stueck():
    S = G.hard(NB, BPM, 'g', 281, 'phr', (0, 1, 0, 5), 8, 34); [S.setz('sfx', b, X.klick(1500), .8) for b in (2, 4, 5, 6, 7)]; S.setz('gross', 8, X.schwert(1900, 1.2), .8); return S
def reel():
    R = Reel(28, NB * B, look='satt', glut=.08, vig=.95)
    kette(R, B, [(0, 4, 'w5k_boss', 0, 28), (4, 8, 'w5k_auge', 0, 50), (8, 13, 'w5k_boss', 30, 90, dict(s=34)), (13, 18, 'w5k_kampf', 4, 50, dict(u='whip', s=16)), (18, 23, 'w5k_kampf', 50, 88, dict(s=18)), (23, 28, 'w5k_kampf', 88, 120, dict(s=18)), (28, 34, 'w5k_kampf', 120, 149, dict(s=22)), (34, NB, 'w5k_auge', 20, 59, dict(s=22))])
    R.text('Vharok wants to 1v1', 0, 4 * B, 320, f=f, g=88, sp=-3, art='cut', aus=0); R.text('accept?', 4 * B, 8 * B, 320, f=f, g=110, sp=-3, art='pop', ein=.12, aus=0); R.text('yes          no', 4.5 * B, 6.4 * B, 450, f=f, g=80, sp=-2, art='pop', ein=.1, aus=0); R.text('he pressed yes for you', 6.4 * B, 8 * B, 450, f=f, g=66, sp=-2, art='cut', aus=0, farb=(255, 120, 90))
    R.text('ok', 13 * B, 18 * B, 320, f=f, g=150, sp=-3, art='pop', ein=.12, aus=.05); R.text('ok wait', 18 * B, 23 * B, 320, f=f, g=150, sp=-3, art='pop', ein=.12, aus=.05); R.text('we said 1v1 not this', 23 * B, 28 * B, 320, f=f, g=88, sp=-3, art='pop', ein=.12, aus=.05)
    R.ende(34.3 * B, y=930, dunkel=.55, f=f, g=128, sp=-4)
    R.fuer('t', ende=dict(frage='yes or no?'))
    R.fuer('y', stil=dict(betont=('1v1', 'accept', 'yes', 'ok', 'wait')), ende=dict(knopf='SUBSCRIBE FOR ROUND 2'))
    R.cover = 9.5 * B; return R
if __name__ == '__main__': los('s28', reel, stueck)

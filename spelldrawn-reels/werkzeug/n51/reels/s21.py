import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from reel import *
BPM = 140; B = 60 / BPM; NB = 34; f = 'big-shoulders-display-900'
def stueck():
    S = G.hard(NB, BPM, 'd', 213, 'phr', (0, 0, 1, 0), 8, 30); [S.setz('gross', b, X.schritt('schnee') if 0 else X.einschlag(1.0, 36), .6) for b in (0, 2, 4, 6)]; return S
def reel():
    R = Reel(21, NB * B, look='kino', glut=.06, vig=.9, korn=4)
    kette(R, B, [(0, 4, 'w2k_boss', 0, 28, dict(z=(1.1, 1.0), s=18)), (4, 8, 'w2k_auge', 0, 50), (8, 13, 'w2k_boss', 30, 97, dict(s=34)), (13, 18, 'w2k_kampf', 4, 54, dict(u='whip', s=16)), (18, 22, 'w2k_kampf', 54, 90, dict(s=16)), (22, 26, 'w2k_kampf', 90, 122, dict(s=20)), (26, 30, 'w2k_kampf', 122, 149, dict(s=20)), (30, NB, 'w2k_auge', 30, 59, dict(s=22))])
    R.text('you: 1.70 m', 0, 4 * B, 320, f=f, g=140, art='cut', aus=0); R.text('him: not 1.70 m', 4 * B, 8 * B, 320, f=f, g=140, art='pop', ein=.12, aus=0)
    R.text('HRODGRIM', 8 * B, 13 * B, 300, f=f, g=190, sp=4, art='pop', ein=.15, aus=.05); R.text('frost giant', 8.4 * B, 13 * B, 440, f=f, g=80, art='fade', ein=.2, aus=.05)
    R.text('aim higher', 13 * B, 18 * B, 320, f=f, g=140, art='pop', ein=.12, aus=.05); R.text('higher', 18 * B, 22 * B, 300, f=f, g=180, art='pop', ein=.12, aus=.05)
    R.ende(30.3 * B, y=930, dunkel=.55, f=f, g=170)
    R.fuer('t', wort={'you: 1.70 m': 'you: 5\'7', 'him: not 1.70 m': 'him: no'}, ende=dict(frage='you first'))
    R.fuer('y', stil=dict(betont=('him', 'hrodgrim', 'higher')), ende=dict(knopf='SUBSCRIBE BEFORE HE STEPS'))
    R.cover = 9.5 * B; return R
if __name__ == '__main__': los('s21', reel, stueck)

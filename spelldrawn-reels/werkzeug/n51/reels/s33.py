import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from reel import *
BPM = 92; B = 60 / BPM; NB = 23; f = 'bricolage-grotesque-800'
def stueck():
    S = G.lofi(NB, BPM, 'g', 331, 'dur', (0, 3, 1, 4), 0, 20); [S.setz('sfx', b, S.K.klatsch() if 0 else X.klick(1100), .6) for b in (0, 4, 8, 12, 16)]; return S
def reel():
    R = Reel(33, NB * B, look='warm', glut=.06, vig=.55)
    kette(R, B, [(0, 4, 'h_katze', 0, 74), (4, 8, 'h_such2', 0, 39, dict(u='zoom')), (8, 12, 'h_katze2', 0, 59), (12, 16, 'h_katze3', 0, 65), (16, 20, 'h_katze', 30, 74, dict(z=(1.15, 1.36))), (20, NB, 'h_katze2', 20, 50)])
    for a, b, t in ((0, 4, 'our game has 5 bosses'), (4, 8, '85 spells'), (8, 12, '5 worlds'), (12, 16, 'flying brooms'), (16, 20, 'here is the cat')): R.text(t, a * B, b * B, 1330 if a == 16 else 330, f=f, g=94, sp=-3, art='cut' if a == 0 else 'pop', ein=.14, aus=.04)
    R.ende(20.2 * B, y=930, dunkel=.45, f=f, g=128, sp=-3)
    R.fuer('t', wort={'our game has 5 bosses': '5 bosses', 'here is the cat': 'anyway here is the cat'}, ende=dict(frage='name the cat'))
    R.fuer('y', stil=dict(betont=('5', '85', 'brooms', 'cat')), ende=dict(knopf='SUBSCRIBE FOR THE CAT'))
    R.cover = 2 * B; return R
if __name__ == '__main__': los('s33', reel, stueck)

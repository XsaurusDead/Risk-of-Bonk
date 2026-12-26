import sys; sys.path.insert(0, __file__.rsplit('/', 2)[0])
from reel import *
BPM = 96; B = 60 / BPM; NB = 26; f = 'familjen-grotesk-700'
def stueck():
    S = G.kino(NB, BPM, 'e', 74, 'phd', (0, 1, 0, 5), 8, 21); S.setz('sfx', 0, X.wind(4.5), .6); S.setz('sfx', 7, S.K.rueck(1.0 * B, .4), .7); return S
def reel():
    R = Reel(7, NB * B, look='satt', glut=0, vig=.7, korn=2)
    kette(R, B, [(0, 4, 'd_oase', 0, 40), (4, 8, 'd_auf', 0, 26, dict(e='lin', z=(1.15, 1.1))), (8, 13, 'd_auf', 26, 109, dict(e='s', s=26)), (13, 15, 'd_loewin', 14, 43, dict(u='zoom', s=12)), (15, 17, 'd_schlucht', 14, 43, dict(s=12)), (17, 19, 'd_quelle', 4, 40, dict(s=12)), (19, 21, 'd_sternwarte', 6, 43, dict(s=12)), (21, NB, 'd_auf', 84, 109, dict(s=22))])
    R.text('normal desert level', 0, 4 * B, 400, f=f, g=96, sp=-1, schatten=.8, art='cut', aus=0); R.text('right?', 4 * B, 8 * B, 400, f=f, g=96, sp=-1, schatten=.8, art='cut', aus=.05); R.text('look up', 6 * B, 8 * B, 510, f=f, g=96, sp=-1, schatten=.8, art='pop', ein=.15, aus=.05)
    R.text('it is inside a cave', 9 * B, 13 * B, 400, f=f, g=104, sp=-1, schatten=.8, art='pop', ein=.2, aus=.05); R.text('all of it', 15 * B, 19 * B, 400, f=f, g=104, sp=-1, schatten=.8, art='pop', ein=.2, aus=.05)
    R.ende(21.5 * B, y=930, dunkel=.5)
    R.fuer('t', wort={'normal desert level': 'just a normal desert', 'right?': 'wait', 'look up': 'look up'}, ende=dict(frage='how deep are we??'))
    R.fuer('y', wort={'right?': 'wait...'}, stil=dict(betont=('normal', 'look up', 'cave', 'all'),), ende=dict(knopf='SUBSCRIBE FOR MORE'))
    R.cover = 11.5 * B; return R
if __name__ == '__main__': los('s07', reel, stueck)

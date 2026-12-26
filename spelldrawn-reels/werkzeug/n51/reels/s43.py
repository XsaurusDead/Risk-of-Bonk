import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from reel import *
BPM = 80; B = 60 / BPM; NB = 20; f = 'fraunces-700'
Z = ['de_levi', 'e1_pilz', 'e2_phoenix', 'e3_prisma', 'de_baum', 'e5_eis', 'e1_kette', 'de_auge']
def stueck():
    S = G.wave_(NB, BPM, 'd', 433, 'lyd', (0, 4, 1, 5), 0, 17); [(S.setz('sfx', i * 2 + .1, X.rune_zug(1.1 * B, 440 * 2 ** ((0, 2, 4, 7, 9, 11, 12, 14)[i] / 12), .8), 1.2), S.setz('sfx', i * 2 + 1.4, X.rune_fest(880 * 2 ** ((0, 2, 4, 7, 9, 11, 12, 14)[i] / 12), 1.0), .9)) for i in range(8)]; return S
def reel():
    R = Reel(43, NB * B, look='kino', glut=.12, vig=.9); kette(R, B, [(i * 2, i * 2 + 2, n, 0, 40, dict(z=(1.35, 1.2), oy=.4)) for i, n in enumerate(Z)] + [(16, NB, 'de_auge', 40, 110)])
    R.text('oddly satisfying', 0, 2 * B, 260, f=f, g=112, sp=-2, art='cut', aus=.1); R.text('you draw every spell by hand', 6 * B, 12 * B, 260, f=f, g=72, sp=-1, art='fade', ein=.4, aus=.3)
    R.ende(16.5 * B, y=930, dunkel=.5, f=f, g=150, sp=-2); R.fuer('t', ende=dict(frage='which rune was cleanest?')); R.fuer('y', stil=dict(betont=('satisfying', 'hand')), ende=dict(knopf='SUBSCRIBE FOR MORE RUNES')); R.cover = 1.2 * B; return R
if __name__ == '__main__': los('s43', reel, stueck)

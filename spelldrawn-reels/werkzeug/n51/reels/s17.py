import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from reel import *
BPM = 122; B = 60 / BPM; NB = 32; f = 'fraunces-700'
O = [('o1_dorf', 0, 43), ('o1_see', 0, 43), ('o1_muehle', 0, 43), ('o1_wichtel', 0, 43), ('o1_feen', 0, 43), ('o1_aqua', 0, 43), ('m1_solo', 6, 40), ('m1_hin', 40, 79), ('o1_burg', 0, 43)]
def stueck(): return G.house(NB, BPM, 'g', 173, 'dur', (0, 3, 5, 4), 4, 28, afro=False)
def reel():
    R = Reel(17, NB * B, look='satt', glut=.07, vig=.5)
    k = [(0, 4, 'm1_hin', 0, 40)]
    for i, (n, a, b) in enumerate(O): t = 4 + i * 2.66; k.append((t, t + 2.66, n, a, b, dict(u=('whip', 'hoch', 'zoom', 'whipl')[i % 4])))
    k.append((4 + 9 * 2.66, NB, 'm1_vor', 10, 60)); kette(R, B, k)
    R.text('they told me', 0, 4 * B, 330, f=f, g=104, sp=-2, art='cut', aus=0); R.text('to touch grass', 1 * B, 4 * B, 450, f=f, g=104, sp=-2, art='pop', ein=.2, aus=0)
    R.text('so I did', 4 * B, 9.3 * B, 330, f=f, g=104, sp=-2, art='fade', ein=.2, aus=.1)
    R.text('in VR', 12 * B, 17.3 * B, 330, f=f, g=150, sp=-3, art='pop', ein=.2, aus=.1)
    R.text('on a broom', 20 * B, 25.3 * B, 330, f=f, g=128, sp=-3, art='pop', ein=.2, aus=.1)
    R.ende(28.2 * B, y=930, dunkel=.45, f=f, g=132, sp=-3)
    R.fuer('t', wort={'they told me': 'mom: go touch grass', 'to touch grass': 'me:'}, ende=dict(frage='does this count?'))
    R.fuer('y', stil=dict(betont=('grass', 'VR', 'broom')), ende=dict(knopf='LIKE IF THIS COUNTS'))
    R.cover = 2 * B; return R
if __name__ == '__main__': los('s17', reel, stueck)

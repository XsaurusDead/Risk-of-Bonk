import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from reel import *
BPM = 132; B = 60 / BPM; NB = 34; f = 'archivo-black-400'
Q = [('d_mumie', (0, 1), 'sand', 'e', (40, 62)), ('w4g_auge', (0, 14), 'statue', 'g', (14, 44)), ('h1_ranken', (8, 20), 'vines', 'h', (30, 60)), ('g_halle', (4, 10), 'mushrooms', 'k', None), ('w1e_auge', (0, 14), 'tree', 'm', None)]
def stueck():
    S = G.ukg(NB, BPM, 'f', 151, 'dor', (0, 3, 5, 4), 2, 30)
    for i in range(5): b = 2 + i * 5.6; [S.setz('sfx', b + k * .7, X.klick(1200 + 200 * k), .7) for k in range(4)]; S.setz('gross', b + 2.8, X.einschlag(.8, 44), .5)
    return S
def reel():
    R = Reel(15, NB * B, look='satt', glut=.05, vig=.7)
    k = [(0, 2, 'w1e_boss', 30, 50)]; ant = [('d_mumie', 10, 38), ('w4g_boss', 34, 70), ('h1_ranken', 34, 60), ('g_koenigin', 50, 86), ('w1e_boss', 34, 72)]
    for i, (n, (a, b), *_r) in enumerate(Q): t = 2 + i * 5.6; k += [(t, t + 2.8, n, a, b, dict(u='whip' if i else 'cut', z=(1.0, 1.08))), (t + 2.8, t + 5.6, *ant[i], dict(s=26))]
    k += [(30, NB, 'w1e_auge', 20, 59, dict(s=14))]; kette(R, B, k)
    R.text('is it alive?', 0, 2 * B, 330, f=f, g=128, sp=-3, art='cut', aus=0)
    for i, (_, _, t, *_r) in enumerate(Q): a = 2 + i * 5.6; R.text(t, a * B, (a + 5.6) * B, 330, f=f, g=128, sp=-3, art='pop', ein=.12, aus=.04); R.text('YES' if i < 4 else 'VERY', (a + 2.8) * B, (a + 5.6) * B, 480, f=f, g=170, sp=-2, art='pop', ein=.12, aus=.04, farb=(120, 255, 150))
    R.ende(30.4 * B, y=930, dunkel=.55, f=f, g=108)
    R.fuer('t', wort={'is it alive?': 'alive or not alive?'}, ende=dict(frage='how many did you get right?'))
    R.fuer('y', stil=dict(betont=('alive', 'yes', 'very')), ende=dict(knopf='LIKE IF YOU GOT 5/5'))
    R.cover = 1.0 * B; return R
if __name__ == '__main__': los('s15', reel, stueck)

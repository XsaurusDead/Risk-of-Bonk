import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from reel import *
BPM = 88; B = 60 / BPM; NB = 22; f = 'dela-gothic-one-400'
def stueck():
    S = G.lofi(NB, BPM, 'f', 455, 'dur', (0, 3, 4, 3), 0, 20); K = S.K; S.spur('kampf', -13, sc=.2).spur('horn', -15, h=.3)
    for t in (3, 9, 15): [S.setz('kampf', t + p, K.taiko(40, .4), 1) for p in (0, .5, 1, 1.5, 2, 2.5)]; S.setz('horn', t, K.blech(akk('f2', 'phr', (0, 1, 0)[t // 6], 3), 2.6 * B), 1); S.setz('gross', t, K.wucht(1.6, 34, 3), 1)
    return S
def reel():
    R = Reel(45, NB * B, look='satt', glut=.05, vig=.75)
    kette(R, B, [(0, 3, 'o1_dorf', 0, 43), (3, 6, 'h1_ranken', 24, 60, dict(s=30)), (6, 9, 'd_vorn', 0, 60), (9, 12, 'r1_koop', 0, 30, dict(s=30)), (12, 15, 'g_gang', 0, 60), (15, 18, 'g_koenigin', 46, 92, dict(s=34)), (18, NB, 'm1_vor', 10, 70)])
    for i, (a, b) in enumerate((('a calm walk', 'the walk'), ('a smooth landing', 'the landing'), ('one quick cave', 'the cave'))): R.text('expected', i * 6 * B, (i * 6 + 3) * B, 300, f=f, g=60, art='cut', aus=0, farb=(170, 230, 255)); R.text(a, i * 6 * B, (i * 6 + 3) * B, 390, f=f, g=86, art='cut' if i == 0 else 'pop', ein=.12, aus=0); R.text('got', (i * 6 + 3) * B, (i * 6 + 6) * B, 300, f=f, g=60, art='cut', aus=.03, farb=(255, 130, 100)); R.text(b, (i * 6 + 3) * B, (i * 6 + 6) * B, 390, f=f, g=104, art='pop', ein=.12, aus=.03)
    R.ende(18.3 * B, y=930, dunkel=.5, f=f, g=104); R.fuer('t', ende=dict(frage='we do not learn')); R.fuer('y', stil=dict(betont=('expected', 'got')), ende=dict(knopf='LIKE IF THIS IS YOU')); R.cover = 4 * B; return R
if __name__ == '__main__': los('s45', reel, stueck)

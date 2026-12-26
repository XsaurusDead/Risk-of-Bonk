import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from reel import *
BPM = 96; B = 60 / BPM; NB = 24; f = 'bricolage-grotesque-800'
def stueck():
    S = G.lofi(NB, BPM, 'f', 121, 'dur', (0, 3, 4, 3), 0, 12); K = S.K; S.setz('sfx', 11.6, X.band_halt(np.zeros((2, 100)) + .2, .5) if 0 else K.fall(.5), .9); S.spur('kampf', -13, sc=.2).spur('horn', -15, h=.3)
    for t in (12, 16): [S.setz('kampf', t + p, K.taiko(38, .4), 1) for p in (0, .75, 1.5, 2, 2.75, 3.25)]; S.setz('horn', t, K.blech(akk('f2', 'phr', (0, 1)[t // 4 % 2], 3), 3.5 * B), 1)
    S.setz('gross', 12, K.wucht(1.8, 34, 3), 1.2); S.setz('gross', 20, K.wucht(2, 31, 3), 1); S.setz('horn', 20, K.blech(akk('f2', 'phr', 0, 4), 3 * B, r=1), 1); return S
def reel():
    R = Reel(12, NB * B, look='satt', glut=.05, vig=.75)
    kette(R, B, [(0, 3, 'g_ein', 0, 70), (3, 6, 'g_gang', 0, 76, dict(u='schwarz')), (6, 9, 'g_halle', 0, 76), (9, 12, 'g_koenigin', 0, 40, dict(z=(1.05, 1.15))), (12, 16, 'g_koenigin', 114, 152, dict(s=20, z=(1.3, 1.12), oy=.46)), (16, 20, 'g_koenigin', 60, 104, dict(s=22, z=(1.15, 1.25), oy=.48)), (20, NB, 'g_koenigin', 118, 159, dict(s=20))])
    for a, b, t in ((0, 3, 'cute cave'), (3, 6, 'cute tunnel'), (6, 9, 'cute mushrooms'), (9, 12, 'cute little guy'), (12, 16, 'NOT CUTE')): R.text(t, a * B, b * B, 330, f=f, g=108 if a < 12 else 150, sp=-3, art='cut' if a == 0 else 'pop', ein=.15, aus=.05)
    R.ende(20.3 * B, y=930, dunkel=.55, f=f, g=128, sp=-3)
    R.fuer('t', ende=dict(frage='his name is Morchelbart'))
    R.fuer('y', stil=dict(betont=('cute', 'not cute')), ende=dict(knopf='SUBSCRIBE OR HE FINDS YOU'))
    R.cover = 13 * B; return R
if __name__ == '__main__': los('s12', reel, stueck)

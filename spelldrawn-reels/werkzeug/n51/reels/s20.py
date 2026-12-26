import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from reel import *
BPM = 84; B = 60 / BPM; NB = 21; f = 'fraunces-700'
def stueck():
    S = G.lofi(NB, BPM, 'd', 201, 'dur', (0, 5, 3, 4), 0, 12); K = S.K; S.setz('sfx', 11.5, K.fall(.5), .9); S.spur('kampf', -13, sc=.2).spur('horn', -15, h=.3)
    for t in (12, 15, 18): [S.setz('kampf', t + p, K.taiko(42, .4), 1) for p in (0, .5, 1, 1.5, 2, 2.25, 2.5)]; S.setz('horn', t, K.blech(akk('d2', 'phr', (0, 1)[t // 3 % 2], 3), 2.6 * B), 1)
    S.setz('gross', 12, K.wucht(1.8, 34, 3), 1.2); S.setz('sfx', 12, X.eis(1.0) if hasattr(X, 'eis') else X.glas(1.0), .8); S.setz('gross', 18, K.wucht(2, 31, 3), 1); return S
def reel():
    R = Reel(20, NB * B, look='satt', glut=.08, vig=.6)
    kette(R, B, [(0, 3, 'o2_iglu', 0, 43), (3, 6, 'o2_markt', 0, 43), (6, 9, 'o2_hain', 0, 43), (9, 12, 'h2_eis', 0, 12, dict(z=(1.0, 1.05))), (12, 15, 'h2_eis', 14, 60, dict(s=34)), (15, 18, 'e2_feuerrad', 30, 84, dict(s=26, u='whip')), (18, NB, 'm2_hin', 20, 70)])
    for a, b, t in ((0, 3, 'cozy winter games'), (3, 6, 'tiny market'), (6, 9, 'little snowy forest'), (9, 12, 'hot cocoa soon')): R.text(t, a * B, b * B, 330, f=f, g=94, sp=-2, art='cut' if a == 0 else 'fade', ein=.3, aus=.1)
    R.text('never mind', 12 * B, 15 * B, 330, f='archivo-black-400', g=122, sp=-3, art='pop', ein=.12, aus=.04); R.text('FIRE. FIRE. FIRE.', 15 * B, 18 * B, 330, f='archivo-black-400', g=100, sp=-3, art='pop', ein=.12, aus=.04)
    R.ende(18.3 * B, y=930, dunkel=.5, f=f, g=128, sp=-3)
    R.fuer('t', wort={'cozy winter games': 'cozy winter games be like'}, ende=dict(frage='10/10 would not nap here'))
    R.fuer('y', stil=dict(betont=('cozy', 'tiny', 'cocoa', 'never mind', 'fire')), ende=dict(knopf='SUBSCRIBE FOR MORE COZY'))
    R.cover = 13 * B; return R
if __name__ == '__main__': los('s20', reel, stueck)

import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from reel import *
BPM = 146; B = 60 / BPM; NB = 38; f = 'anton-400'
def stueck():
    S = G.dubstep(NB, BPM, 'd', 291, 'phd', (0, 0, 1, 5), 12, 34); [S.setz('gross', b, X.fluegel(1, .8), .9) for b in (0, 3, 6)]; S.setz('sfx', 8, X.feuer(1.5), .9); S.setz('gross', 12, X.explosion(2.4), .7); return S
def reel():
    R = Reel(29, NB * B, look='satt', glut=.08, vig=.95)
    kette(R, B, [(0, 3, 'o5_halle', 0, 43), (3, 6, 'w5e_auge', 0, 50), (6, 9, 'w5e_boss', 0, 32), (9, 12, 'w5_atem', 0, 26), (12, 18, 'w5_atem', 26, 96, dict(s=36)), (18, 24, 'w5e_kampf', 4, 54, dict(u='whip', s=18)), (24, 29, 'w5e_kampf', 54, 100, dict(s=20)), (29, 34, 'w5e_kampf', 100, 149, dict(s=20)), (34, NB, 'w5e_boss', 34, 70, dict(s=28))])
    for a, b, t in ((0, 3, 'last level'), (3, 6, 'last boss'), (6, 9, 'last potion'), (9, 12, 'last words?')): R.text(t, a * B, b * B, 310, f=f, g=150, art='cut' if a == 0 else 'pop', ein=.12, aus=0)
    R.text('AZGOR', 18 * B, 24 * B, 290, f=f, g=220, sp=4, art='pop', ein=.12, aus=.05)
    R.ende(34.3 * B, y=930, dunkel=.55, f=f, g=170, sp=4)
    R.fuer('t', wort={'last level': 'last level', 'last potion': '0 potions left'}, ende=dict(frage='last words?'))
    R.fuer('y', stil=dict(betont=('last', 'azgor')), ende=dict(knopf='COMMENT YOUR LAST WORDS'))
    R.cover = 14 * B; return R
if __name__ == '__main__': los('s29', reel, stueck)

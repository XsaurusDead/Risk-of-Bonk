import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from reel import *
BPM = 112; B = 60 / BPM; NB = 28; f = 'space-grotesk-700'
def stueck():
    S = G.wave_(NB, BPM, 'b', 341, 'pent', (0, 3, 1, 4), 4, 24); [S.setz('sfx', 4 + i * .5, X.glanz(880 * 2 ** ((0, 3, 5, 7, 10, 12)[i % 6] / 12), 4, .7), .28) for i in range(40)]; return S
def reel():
    R = Reel(34, NB * B, look='kalt', glut=.14, vig=.9)
    kette(R, B, [(0, 4, 'sk_baum', 18, 42), (4, 10, 'sk_baum', 42, 112), (10, 16, 'sk_nah', 28, 104, dict(u='zoom')), (16, 20, 'sk_baum', 110, 159, dict(z=(1.1, 1.0), s=10)), (20, 24, 'e3_prisma', 30, 84, dict(u='whip', s=20)), (24, NB, 'sk_nah', 60, 109)])
    R.text('82 skills', 0, 4 * B, 300, f=f, g=140, sp=-4, art='cut', aus=0); R.text('right in front of you', 1.5 * B, 4 * B, 420, f=f, g=70, sp=-2, art='pop', ein=.14, aus=0)
    for a, b, t in ((4, 10, '5 branches'), (10, 16, 'one you'), (16, 20, 'pick carefully'), (20, 24, 'or pick explosions')): R.text(t, a * B, b * B, 300, f=f, g=104, sp=-3, art='pop', ein=.14, aus=.04)
    R.ende(24.3 * B, y=930, dunkel=.55, f=f, g=128, sp=-4); R.fuer('t', wort={'82 skills': 'our skill tree', 'right in front of you': 'is a hologram'}, ende=dict(frage='first skill?')); R.fuer('y', stil=dict(betont=('82', '5', 'one', 'explosions')), ende=dict(knopf='LIKE FOR THE HOLOGRAM')); R.cover = 9 * B; return R
if __name__ == '__main__': los('s34', reel, stueck)

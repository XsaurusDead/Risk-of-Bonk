import sys; sys.path.insert(0, __file__.rsplit('/', 2)[0])
from reel import *
BPM = 140; B = 60 / BPM; NB = 36; f = 'anton-400'
def stueck():
    S = G.dubstep(NB, BPM, 'f', 81, 'phr', (0, 0, 5, 1), 8, 30); [S.setz('gross', b, X.stein(1.0), .5) for b in (2, 3.5, 5, 6, 7)]; S.setz('sfx', 7.2, S.K.fall(.4), .6); [S.setz('gross', 8 + 4 * i, X.einschlag(1.2, 38), .5) for i in range(5)]; return S
def reel():
    R = Reel(8, NB * B, look='satt', glut=.06, vig=.9, korn=4)
    kette(R, B, [(0, 8, 'd_mumie', 0, 62, dict(z=(1.08, 1.0))), (8, 11, 'd_mumie', 62, 119, dict(s=26)), (11, 12, 'e4_meteor', 4, 30, dict(u='whip')), (12, 16, 'e4_meteor', 30, 80, dict(s=28)), (16, 17, 'e4_fuchs', 4, 30, dict(u='whip')), (17, 20, 'e4_fuchs', 32, 78, dict(s=20)), (20, 21, 'e4_vulkan', 4, 30, dict(u='whip')), (21, 24, 'e4_vulkan', 32, 88, dict(s=26)), (24, 25, 'e4_singul', 4, 30, dict(u='whip')), (25, 30, 'e4_singul', 32, 112, dict(s=30)), (30, NB, 'e4_meteor', 60, 82, dict(s=30))])
    R.text('why is the sand moving', 0, 8 * B, 300, f=f, g=104, art='cut', aus=0); R.text('oh.', 8 * B, 11 * B, 300, f=f, g=170, art='pop', ein=.15, aus=.05)
    for a, b, t in ((12, 16, 'METEOR'), (17, 20, 'FLAME FOX'), (21, 24, 'VOLCANO'), (25, 30, 'SINGULARITY')): R.text(t, a * B, b * B, 300, f=f, g=150, sp=2, art='pop', ein=.15, aus=.05)
    R.ende(30.4 * B, y=930, dunkel=.6, f=f, g=170, sp=4)
    R.fuer('t', wort={'why is the sand moving': 'why is the sand moving??', 'oh.': 'OH'}, ende=dict(frage='fight or run?'))
    R.fuer('y', wort={'oh.': 'OH NO'}, stil=dict(f='anton-400', betont=('moving', 'oh no', 'meteor', 'fox', 'volcano', 'singularity')), ende=dict(knopf='LIKE IF YOU\'D FIGHT'))
    R.cover = 9.5 * B; return R
if __name__ == '__main__': los('s08', reel, stueck)

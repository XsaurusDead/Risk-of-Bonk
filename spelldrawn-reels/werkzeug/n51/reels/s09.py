import sys; sys.path.insert(0, __file__.rsplit('/', 2)[0])
from reel import *
BPM = 76; B = 60 / BPM; NB = 19; f = 'bricolage-grotesque-800'
def stueck():
    S = G.trap(NB, BPM * 2 if 0 else 152, 'c', 92, 'phd', (0, 1, 0, 5), 8, 32, inst='saite') if 0 else G.trap(NB * 2, 152, 'c', 92, 'phd', (0, 1, 0, 5), 12, 32, inst='saite'); [S.setz('gross', b, X.stein(1.1), .6) for b in (6, 8, 10)]; S.setz('gross', 12, X.grollen(1.6, 44), .8); return S
def reel():
    R = Reel(9, NB * B, look='satt', glut=.05, vig=.85)
    kette(R, B, [(0, 3, 'w4g_auge', 0, 56), (3, 6, 'w4g_boss', 0, 34, dict(z=(1.1, 1.0))), (6, 9, 'w4g_boss', 34, 96, dict(s=34)), (9, 12.5, 'w4g_kampf', 6, 72, dict(u='whip', s=16)), (12.5, 14.2, 'w4g_kampf', 72, 92, dict(s=22)), (14.2, 16, 'w4g_kampf', 130, 149, dict(s=18, z=(1.18, 1.05))), (16, NB, 'w4g_auge', 20, 58, dict(s=26))])
    R.text('nice statue', 0, 3 * B, 330, f=f, g=112, sp=-2, art='cut', aus=0); R.text('very detailed', 3 * B, 5.2 * B, 330, f=f, g=112, sp=-2, art='cut', aus=0); R.text('it blinked', 5.2 * B, 6 * B, 330, f=f, g=112, sp=-2, art='cut', aus=0)
    R.text('KHAZ-UR', 6 * B, 9 * B, 300, f='cinzel-900', g=150, sp=4, art='weit', ein=.5, aus=.05, fest=1) if 0 else R.text('KHAZ-UR', 6 * B, 9 * B, 300, f='cinzel-900', g=150, art='pop', ein=.2, aus=.05); R.text('the sand golem', 6.3 * B, 9 * B, 420, f='cinzel-700', g=60, art='fade', ein=.2, aus=.05)
    R.ende(16.3 * B, y=930, dunkel=.55, f=f, g=128, sp=-3)
    R.fuer('t', wort={'nice statue': 'cool statue', 'very detailed': 'so detailed', 'it blinked': 'wait it blinked'}, ende=dict(frage='he was standing there the whole time'))
    R.fuer('y', stil=dict(betont=('statue', 'blinked', 'khaz-ur')), ende=dict(knopf='SUBSCRIBE FOR MORE BOSSES'))
    R.cover = 7.5 * B; return R
if __name__ == '__main__': los('s09', reel, stueck)

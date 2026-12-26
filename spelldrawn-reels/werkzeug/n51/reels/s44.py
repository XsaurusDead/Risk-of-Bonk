import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from reel import *
BPM = 142; B = 60 / BPM; NB = 36; f = 'inter-tight-900'
Z = [(4, 'solo', 'm2_solo', 0, 60), (8, 'squad', 'm2_crew', 10, 70), (12, 'solo', 'w1e_auge', 0, 50), (16, 'squad', 'w1e_kampf', 50, 110), (20, 'solo', 'g_gang', 0, 60), (24, 'squad', 'r2_koop', 120, 190)]
def stueck(): return G.trap(NB, BPM, 'a', 444, 'moll', (0, 5, 3, 4), 4, 30, inst='pluck')
def reel():
    R = Reel(44, NB * B, look='satt', glut=.06, vig=.8); kette(R, B, [(0, 4, 'm3_hin', 4, 56)] + [(t, t + (4 if i < 5 else 6), n, a, b, dict(u=('whip', 'whipl')[i % 2], s=16)) for i, (t, _, n, a, b) in enumerate(Z)] + [(30, NB, 'm1_crew', 30, 90)])
    R.text('solo or squad?', 0, 4 * B, 330, f=f, g=118, sp=-4, art='cut', aus=0); [R.text(w, t * B, (t + (4 if t < 24 else 6)) * B, 330, f=f, g=170, sp=-5, art='pop', ein=.12, aus=.04, farb=(255, 255, 255) if w == 'solo' else (255, 214, 90)) for t, w, *_r in Z]
    R.text('1 to 4 players', 24.8 * B, 30 * B, 480, f='inter-tight-700', g=70, sp=-2, art='pop', ein=.14, aus=.04); R.ende(30.4 * B, y=930, dunkel=.5, f=f, g=128, sp=-4)
    R.fuer('t', ende=dict(frage='solo or squad?')); R.fuer('y', stil=dict(betont=('squad', '4')), ende=dict(knopf='TAG YOUR SQUAD' if 0 else 'COMMENT: SOLO OR SQUAD')); R.cover = 1.5 * B; return R
if __name__ == '__main__': los('s44', reel, stueck)

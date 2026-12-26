import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from reel import *
BPM = 144; B = 60 / BPM; NB = 36; f = 'unifraktur' if 0 else 'cinzel-900'
def stueck():
    S = G.trap(NB, BPM, 'd', 255, 'hm', (0, 3, 4, 0), 8, 32, inst='glocke'); [S.setz('sfx', b, X.schritt('stein'), 1.0) for b in range(8)]; S.setz('gross', 8, X.schwert(1700, 1.4), .8); return S
def reel():
    R = Reel(25, NB * B, look='kino', glut=.08, vig=1.0, korn=5)
    kette(R, B, [(0, 4, 'o3_gruft', 0, 43), (4, 8, 'w3e_auge', 0, 50), (8, 14, 'w3e_boss', 26, 98, dict(s=32)), (14, 20, 'w3e_kampf', 4, 54, dict(u='whip', s=16)), (20, 26, 'w3e_kampf', 54, 104, dict(s=18)), (26, 32, 'w3e_kampf', 104, 149, dict(s=20)), (32, NB, 'w3e_auge', 20, 59, dict(s=20))])
    R.text('they buried him', 0, 4 * B, 330, f=f, g=84, art='cut', aus=0); R.text('for a reason', 4 * B, 8 * B, 330, f=f, g=84, art='fade', ein=.25, aus=0); R.text('MORL', 8 * B, 14 * B, 290, f=f, g=210, art='pop', ein=.2, aus=.05); R.text('ruler of the coal mine', 8.4 * B, 14 * B, 440, f='cinzel-700', g=54, art='fade', ein=.3, aus=.05)
    R.ende(32.3 * B, y=930, dunkel=.55, f=f, g=112)
    R.fuer('t', wort={'they buried him': 'we found a grave in the mine', 'for a reason': 'it is empty'}, ende=dict(frage='we want to go home'))
    R.fuer('y', wort={'they buried him': 'we found a grave', 'for a reason': 'it is empty'}, stil=dict(betont=('grave', 'empty', 'morl')), ende=dict(knopf='LIKE TO PAY RESPECTS'))
    R.cover = 10 * B; return R
if __name__ == '__main__': los('s25', reel, stueck)

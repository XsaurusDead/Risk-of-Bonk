import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from reel import *
BPM = 145; B = 60 / BPM; NB = 36; f = 'bricolage-grotesque-800'
def stueck():
    S = G.phonk(NB, BPM, 'f#', 184, 'phr', (0, 0, 1, 0), 6, 32); [S.setz('gross', b, X.einschlag(.9, 40), .5) for b in (6, 12, 18, 24)]; return S
def reel():
    R = Reel(18, NB * B, look='satt', glut=.06, vig=.8)
    kette(R, B, [(0, 6, 'm1_crew', 0, 48), (6, 9, 'm1_crew', 48, 62, dict(z=(1.5, 1.75), oy=.42, s=26)), (9, 12, 'e1_welt', 60, 100, dict(u='whip')), (12, 15, 'm1_solo', 0, 34, dict(s=26)), (15, 18, 'm1_solo', 34, 70), (18, 21, 'd_loop', 6, 44, dict(s=26)), (21, 24, 'd_loop', 44, 90), (24, 28, 'r1_koop', 0, 44, dict(s=26)), (28, 32, 'r1_koop', 120, 170), (32, NB, 'm1_crew', 70, 108, dict(s=20))])
    R.text('the 4 friends', 0, 3 * B, 320, f=f, g=120, sp=-4, art='cut', aus=0); R.text('in every squad', 3 * B, 6 * B, 320, f=f, g=120, sp=-4, art='pop', ein=.12, aus=0)
    for a, b, n, t in ((6, 12, '1', 'the one who read the guide'), (12, 18, '2', 'the one with the best outfit'), (18, 24, '3', 'the one who is not listening'), (24, 32, '4', 'the one on the floor')): R.text(n, a * B, b * B, 280, f=f, g=170, art='pop', ein=.12, aus=.04, farb=(255, 220, 130)); R.text(t, a * B, b * B, 420, f=f, g=72, sp=-2, art='pop', ein=.12, aus=.04)
    R.ende(32.4 * B, y=930, dunkel=.55, f=f, g=128, sp=-3)
    R.fuer('t', ende=dict(frage='tag number 4'))
    R.fuer('y', stil=dict(betont=('4', 'squad', 'guide', 'outfit', 'not', 'floor')), ende=dict(knopf='WHICH ONE ARE YOU?'))
    R.cover = 4 * B; return R
if __name__ == '__main__': los('s18', reel, stueck)

import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from reel import *
BPM = 150; B = 60 / BPM; NB = 42; f = 'anton-400'
Z = [('w1e_boss', 'w1e_kampf', 'EICHBART'), ('w2e_boss', 'w2e_kampf', 'HRIMGAR'), ('w3e_boss', 'w3e_kampf', 'MORL'), ('w4_boss', 'w4_kampf', 'KHERET'), ('w5e_boss', 'w5_atem', 'AZGOR')]
def stueck():
    S = G.phonk(NB, BPM, 'd', 384, 'phd', (0, 0, 1, 5), 3, 38); [S.setz('gross', 3 + i * 7, X.einschlag(1.2, 34), .6) for i in range(5)]; return S
def reel():
    R = Reel(38, NB * B, look='kino', glut=.08, vig=.95, korn=4)
    k = [(0, 3, 'w4_auge', 0, 34)]
    for i, (n, q, _) in enumerate(Z): t = 3 + i * 7; k += [(t, t + 3, n, 34, 74, dict(s=34)), (t + 3, t + 7, q, 26 if q == 'w5_atem' else 50, 80 if q == 'w5_atem' else 104, dict(u='whip', s=16))]
    k.append((38, NB, 'w5e_boss', 34, 90, dict(s=28))); kette(R, B, k)
    R.text('5 bosses. no spoilers', 0, 3 * B, 310, f=f, g=112, art='cut', aus=0); [R.text(t, (3 + i * 7) * B, (10 + i * 7) * B, 290, f=f, g=200, sp=3, art='pop', ein=.12, aus=.04) for i, (_, _, t) in enumerate(Z)]
    [R.text(f'{i + 1}/5', (3 + i * 7) * B, (10 + i * 7) * B, 450, f=f, g=80, art='pop', ein=.12, aus=.04, farb=(255, 214, 110)) for i in range(5)]
    R.ende(38.4 * B, y=930, dunkel=.6, f=f, g=170, sp=4)
    R.fuer('t', wort={'5 bosses. no spoilers': 'oops, all 5 bosses'}, ende=dict(frage='hardest one?'))
    R.fuer('y', wort={'5 bosses. no spoilers': 'all 5 bosses'}, stil=dict(betont=('5', 'eichbart', 'hrimgar', 'morl', 'kheret', 'azgor')), ende=dict(knopf='WHO IS THE HARDEST?'))
    R.cover = 32 * B; return R
if __name__ == '__main__': los('s38', reel, stueck)

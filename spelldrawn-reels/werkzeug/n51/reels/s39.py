import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from reel import *
BPM = 126; B = 60 / BPM; NB = 32; f = 'space-grotesk-700'
Z = [('w1k_boss', 'the pig'), ('w2k_boss', 'the giant'), ('w3k_fall', 'the spider'), ('w4g_boss', 'the statue'), ('w5k_boss', 'the knight')]
def stueck(): return G.ukg(NB, BPM, 'd', 392, 'phr', (0, 1, 0, 5), 3, 28)
def reel():
    R = Reel(39, NB * B, look='satt', glut=.05, vig=.8)
    k = [(0, 3, 'w1k_auge', 0, 40)]
    for i, (n, _) in enumerate(Z): t = 3 + i * 4; k.append((t, t + 4, n, *{'w1k_boss': (4, 46), 'w3k_fall': (37, 79)}.get(n, (34, 84)), dict(u='whip', s=26)))
    k += [(23, 28, 'w5k_kampf', 50, 110, dict(s=22)), (28, NB, 'w2k_auge', 0, 50)]; kette(R, B, k)
    R.text('pick one to fight', 0, 3 * B, 330, f=f, g=100, sp=-3, art='cut', aus=0); [R.text(f'{"ABCDE"[i]}: {t}', (3 + i * 4) * B, (7 + i * 4) * B, 330, f=f, g=110, sp=-3, art='pop', ein=.12, aus=.04) for i, (_, t) in enumerate(Z)]
    R.text('the other 4 fight you', 23 * B, 28 * B, 330, f=f, g=88, sp=-3, art='pop', ein=.12, aus=.04, farb=(255, 130, 100)); R.ende(28.3 * B, y=930, dunkel=.55, f=f, g=128, sp=-3)
    R.fuer('t', ende=dict(frage='A, B, C, D or E?')); R.fuer('y', stil=dict(betont=('one', 'A:', 'B:', 'C:', 'D:', 'E:', '4')), ende=dict(knopf='COMMENT A LETTER')); R.cover = 1.5 * B; return R
if __name__ == '__main__': los('s39', reel, stueck)

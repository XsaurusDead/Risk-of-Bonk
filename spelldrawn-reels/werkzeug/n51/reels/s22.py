import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from reel import *
BPM = 150; B = 60 / BPM; NB = 40; f = 'anton-400'
Z = [('e2_feuerrad', (28, 84), 'fire wheel'), ('e2_phoenix', (24, 68), 'phoenix'), ('e2_vulkan', (30, 94), 'volcano'), ('e2_drache', (50, 130), 'dragon')]
def stueck():
    S = G.phonk(NB, BPM, 'e', 223, 'hm', (0, 5, 0, 6), 4, 36); [S.setz('sfx', 4 + i * 8, X.feuer(1.4), .7) for i in range(4)]; return S
def reel():
    R = Reel(22, NB * B, look='satt', glut=.08, vig=.85)
    k = [(0, 4, 'o2_burg', 0, 40)]
    for i, (n, (a, b), _) in enumerate(Z): t = 4 + i * 8; k += [(t, t + 2, n, 4, 26, dict(u='whip')), (t + 2, t + 5, n, a, (a + b) // 2, dict(s=28)), (t + 5, t + 8, n, (a + b) // 2, b, dict(z=(1.2, 1.35), s=16))]
    k.append((36, NB, 'e2_drache', 120, 160, dict(s=30))); kette(R, B, k)
    R.text('how to melt an ice level', 0, 4 * B, 320, f=f, g=104, art='cut', aus=0)
    for i, (_, _, t) in enumerate(Z): a = 4 + i * 8; R.text(f'{(25, 50, 75, 100)[i]}%', (a + 2) * B, (a + 8) * B, 300, f=f, g=180, art='pop', ein=.12, aus=.04, farb=(255, 170, 70)); R.text(t, (a + 2) * B, (a + 8) * B, 440, f=f, g=96, art='pop', ein=.12, aus=.04)
    R.ende(36.4 * B, y=930, dunkel=.6, f=f, g=170, sp=4)
    R.fuer('t', ende=dict(frage='too much?'))
    R.fuer('y', wort={'how to melt an ice level': 'how to melt an ice level'}, stil=dict(betont=('melt', '25%', '50%', '75%', '100%')), ende=dict(knopf='LIKE FOR 200%'))
    R.cover = 32 * B; return R
if __name__ == '__main__': los('s22', reel, stueck)

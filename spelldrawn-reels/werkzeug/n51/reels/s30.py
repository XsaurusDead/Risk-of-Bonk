import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from reel import *
BPM = 116; B = 60 / BPM; NB = 30; f = 'inter-tight-700'
Z = [('m5_hin', 0, 40, '★☆☆☆☆', 'way too warm'), ('h5_imp', 40, 84, '★★☆☆☆', 'staff was jumping on us'), ('w5k_boss', 34, 80, '★☆☆☆☆', 'reception was rude'), ('w5_atem', 26, 80, '★★★☆☆', 'free barbecue'), ('m5_crew', 20, 70, '★★★★★', 'great view though')]
def stueck(): return G.house(NB, BPM, 'e', 302, 'phr', (0, 1, 0, 5), 2, 26, afro=False)
def reel():
    R = Reel(30, NB * B, look='satt', glut=.06, vig=.85)
    k = [(0, 2, 'o5_halle', 0, 24)]
    for i, (n, a, b, _, _) in enumerate(Z): t = 2 + i * 4.8; k.append((t, t + 4.8, n, a, b, dict(u=('whip', 'zoom', 'whipl', 'hoch', 'whip')[i], s=14)))
    k.append((26, NB, 'm5_vor', 10, 60)); kette(R, B, k)
    R.text('if hell had', 0, 2 * B, 330, f='inter-tight-900', g=118, sp=-4, art='cut', aus=0); R.text('reviews', 0, 2 * B, 460, f='inter-tight-900', g=118, sp=-2, art='cut', aus=0)
    for i, (_, _, _, s, t) in enumerate(Z): a = 2 + i * 4.8; R.text(s, a * B, (a + 4.8) * B, 330, f='sterne-400', g=110, art='pop', ein=.12, aus=.04, farb=(255, 206, 90)); R.text(t, a * B, (a + 4.8) * B, 450, f=f, g=74, sp=-2, art='pop', ein=.12, aus=.04)
    R.ende(26.3 * B, y=930, dunkel=.5, f='inter-tight-900', g=128, sp=-4)
    R.fuer('t', wort={'if hell had': 'if hell had reviews', 'reviews': 'it would be this'}, ende=dict(frage='leave your review'))
    R.fuer('y', wort={}, stil=dict(betont=('hell', 'warm', 'rude', 'barbecue', 'view')), ende=dict(knopf='LIKE = 5 STARS'))
    R.cover = 1 * B; return R
if __name__ == '__main__': los('s30', reel, stueck)

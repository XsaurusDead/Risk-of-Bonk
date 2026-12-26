import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from reel import *
BPM = 104; B = 60 / BPM; NB = 27; f = 'archivo-black-400'
O = [('o3_dom', 'crystal cathedral', 'rent: 3 crystals'), ('o3_pilze', 'mushroom lake', 'very damp'), ('o3_schmiede', 'dwarf forge', 'loud, warm'), ('o3_geister', 'ghost village', 'quiet neighbours'), ('o3_gruft', 'royal crypt', 'roommate included')]
def stueck(): return G.house(NB, BPM, 'c', 264, 'dor', (0, 3, 4, 3), 2, 24, afro=True)
def reel():
    R = Reel(26, NB * B, look='satt', glut=.09, vig=.75)
    k = [(0, 2, 'm3_hin', 0, 20)]
    for i, (n, _, _) in enumerate(O): t = 2 + i * 4.4; k.append((t, t + 4.4, n, 0, 43, dict(u=('whip', 'hoch', 'zoom', 'whipl', 'whip')[i], s=8)))
    k.append((24, NB, 'm3_vor', 10, 60)); kette(R, B, k)
    R.text('apartments', 0, 2 * B, 330, f=f, g=118, sp=-3, art='cut', aus=0); R.text('100% underground', 0, 2 * B, 450, f=f, g=84, sp=-2, art='cut', aus=0)
    for i, (_, t, z) in enumerate(O): a = 2 + i * 4.4; R.text(t, a * B, (a + 4.4) * B, 330, f=f, g=88, sp=-2, art='pop', ein=.12, aus=.04); R.text(z, (a + .8) * B, (a + 4.4) * B, 440, f='inter-tight-600', g=62, art='pop', ein=.12, aus=.04, farb=(255, 226, 150))
    R.ende(24.3 * B, y=930, dunkel=.5, f=f, g=108)
    R.fuer('t', wort={'apartments': 'apartment hunting', '100% underground': 'but underground'}, ende=dict(frage='which one are you taking?'))
    R.fuer('y', wort={'apartments': 'pick your new home', '100% underground': 'all underground'}, stil=dict(betont=('home', 'crystal', 'damp', 'loud', 'quiet', 'roommate')), ende=dict(knopf='COMMENT YOUR ROOM'))
    R.cover = 4 * B; return R
if __name__ == '__main__': los('s26', reel, stueck)

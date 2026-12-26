import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from reel import *
BPM = 118; B = 60 / BPM; NB = 31; f = 'instrument-serif-400'
O = [('h_kuppel', 'the living room', 0, 83), ('k_besen', 'the garage', 0, 89), ('k_kostuem', 'the closet', 0, 69), ('h_salon', 'the man cave' if 0 else 'the tv room (no tv)', 0, 83), ('h_stern', 'the office', 0, 83), ('h_aqua', 'the pet', 0, 65), ('h_museum', 'the ex collection' if 0 else 'the other pets', 0, 83)]
def stueck(): return G.house(NB, BPM, 'a', 322, 'dor', (0, 3, 4, 0), 3, 27, afro=False)
def reel():
    R = Reel(32, NB * B, look='warm', glut=.08, vig=.6)
    k = [(0, 3, 'h_globus', 0, 60)]
    for i, (n, _, a, b) in enumerate(O): t = 3 + i * 3.43; k.append((t, t + 3.43, n, a, b, dict(u=('whip', 'zoom', 'whipl', 'hoch')[i % 4], s=6)))
    k.append((27, NB, 'h_globus', 50, 89)); kette(R, B, k)
    R.text('house tour', 0, 3 * B, 330, f=f, g=170, sp=-3, art='cut', aus=0)
    for i, (_, t, _, _) in enumerate(O): a = 3 + i * 3.43; R.text(t, a * B, (a + 3.43) * B, 330, f=f, g=124, sp=-2, art='pop', ein=.14, aus=.04)
    R.ende(27.3 * B, y=930, dunkel=.5, f=f, g=150, sp=-2)
    R.fuer('t', wort={'house tour': 'wizard house tour'}, ende=dict(frage='rate my setup'))
    R.fuer('y', wort={'house tour': 'wizard house tour'}, stil=dict(betont=('wizard', 'garage', 'closet', 'office', 'pet', 'pets')), ende=dict(knopf='LIKE IF YOU\'D MOVE IN'))
    R.cover = 1.4 * B; return R
if __name__ == '__main__': los('s32', reel, stueck)

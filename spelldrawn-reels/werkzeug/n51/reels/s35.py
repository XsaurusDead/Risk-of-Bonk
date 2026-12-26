import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from reel import *
BPM = 124; B = 60 / BPM; NB = 32; f = 'instrument-serif-400'
Z = [('the outfit', 'k_kostuem', 0, 60), ('no', 's_1', 0, 29), ('no', 's_3', 0, 29), ('yes', 's_2', 0, 29), ('the wand', 'h_stab', 0, 64), ('the ride', 'k_besen', 20, 89), ('ok, late now', 'm1_solo', 6, 70)]
T = [3, 7, 9, 11, 14, 18, 22, 27]
def stueck(): return G.house(NB, BPM, 'f', 353, 'dor', (0, 3, 5, 4), 3, 27, afro=False)
def reel():
    R = Reel(35, NB * B, look='warm', glut=.07, vig=.55)
    k = [(0, 3, 'h_kuppel', 0, 50)] + [(T[i], T[i + 1], n, a, b, dict(u=('zoom', 'cut', 'cut', 'cut', 'whip', 'whipl', 'hoch')[i] if i else 'zoom')) for i, (_, n, a, b) in enumerate(Z)] + [(27, NB, 'm1_crew', 30, 90)]
    k = [tuple(list(x[:5]) + [{a: b for a, b in x[5].items() if b != 'cut'}]) if len(x) > 5 else x for x in k]; kette(R, B, k)
    R.text('get ready with me', 0, 3 * B, 320, f=f, g=140, sp=-2, art='cut', aus=0); R.text('to fight a tree', 1.2 * B, 3 * B, 450, f=f, g=140, sp=-2, art='pop', ein=.14, aus=0); [R.text(t, T[i] * B, T[i + 1] * B, 330, f=f, g=150, sp=-2, art='pop', ein=.12, aus=.03) for i, (t, *_r) in enumerate(Z)]
    R.ende(27.3 * B, y=930, dunkel=.5, f=f, g=150, sp=-2)
    R.fuer('t', wort={'get ready with me': 'GRWM: wizard edition'}, ende=dict(frage='outfit 1, 2 or 3?')); R.fuer('y', wort={'get ready with me': 'get ready with me: wizard edition' if 0 else 'get ready with me'}, stil=dict(betont=('ready', 'tree', 'yes', 'no', 'wand', 'ride', 'late')), ende=dict(knopf='LIKE FOR THE OUTFIT')); R.cover = 12 * B; return R
if __name__ == '__main__': los('s35', reel, stueck)

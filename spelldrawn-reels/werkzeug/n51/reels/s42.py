import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from reel import *
BPM = 110; B = 60 / BPM; NB = 28; f = 'fraunces-700'
Z = [('jan / feb', 'frozen valley', 'm2_solo', 0, 60), ('mar / apr / may', 'the meadows', 'm1_solo', 0, 60), ('jun / jul', 'buried desert', 'd_seite', 0, 60), ('aug / sep', 'hell, sorry', 'm5_solo', 0, 60), ('oct / nov / dec', 'the coal mine', 'm3_vor', 0, 36)]
def stueck(): return G.wave_(NB, BPM, 'c', 422, 'lyd', (0, 4, 5, 3), 3, 24)
def reel():
    R = Reel(42, NB * B, look='satt', glut=.08, vig=.6)
    k = [(0, 3, 'm2_vor', 0, 44)]
    for i, (_, _, n, a, b) in enumerate(Z): t = 3 + i * 4.2; k.append((t, t + 4.2, n, a, b, dict(u=('zoom', 'whip', 'hoch', 'whipl', 'zoom')[i])))
    k.append((24, NB, 'm1_crew', 30, 90)); kette(R, B, k)
    R.text('your birth month', 0, 3 * B, 260, f=f, g=104, sp=-2, art='cut', aus=0); R.text('is your world', 0, 3 * B, 378, f=f, g=104, sp=-2, art='cut', aus=0)
    for i, (m, w, *_r) in enumerate(Z): a = 3 + i * 4.2; R.text(m, a * B, (a + 4.2) * B, 260, f=f, g=92, sp=-2, art='pop', ein=.14, aus=.04, farb=(255, 224, 150)); R.text(w, a * B, (a + 4.2) * B, 378, f=f, g=112, sp=-2, art='pop', ein=.14, aus=.04)
    R.ende(24.3 * B, y=930, dunkel=.5, f=f, g=132, sp=-3)
    R.fuer('t', ende=dict(frage='who got hell?')); R.fuer('y', stil=dict(betont=('jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec', 'birth')), ende=dict(knopf='COMMENT YOUR MONTH')); R.cover = 1.4 * B; return R
if __name__ == '__main__': los('s42', reel, stueck)

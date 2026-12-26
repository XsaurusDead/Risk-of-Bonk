import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from reel import *
BPM = 100; B = 60 / BPM; NB = 27; f = 'jetbrains-mono-700'
Z = [('+ flying brooms', 'd_loop', 0, 56), ('+ caves (with someone inside)', 'g_koenigin', 46, 100), ('+ enemies jump out of plants', 'h1_ranken', 18, 60), ('+ revive your friends', 'r1_koop', 90, 180), ('+ 5 divine spells', 'de_knall', 78, 140), ('- personal space', 'w4g_boss', 30, 84)]
def stueck(): return G.lofi(NB, BPM, 'c', 402, 'dor', (0, 3, 4, 3), 0, 24)
def reel():
    R = Reel(40, NB * B, look='satt', glut=.05, vig=.8)
    k = [(0, 3, 'm1_crew', 0, 36)]
    for i, (_, n, a, b) in enumerate(Z): t = 3 + i * 3.5; k.append((t, t + 3.5, n, a, b, dict(u=('hoch', 'whip')[i % 2], s=14)))
    k.append((24, NB, 'd_crew', 20, 80)); kette(R, B, k)
    R.text('PATCH NOTES', 0, 24 * B, 270, f=f, g=60, art='cut', aus=.1, farb=(255, 214, 110), kasten=((20, 22, 28), 22, 26, 1)); R.text('things we added lately', 0, 3 * B, 390, f=f, g=52, art='cut', aus=.0, kasten=((20, 22, 28), 22, 26, 1))
    for i, (t, *_r) in enumerate(Z): a = 3 + i * 3.5; R.text(t, a * B, (a + 3.5) * B, 390, f=f, g=56 if len(t) > 24 else 66, art='pop', ein=.12, aus=.03, kasten=((20, 22, 28), 22, 26, 1), farb=(140, 255, 160) if t[0] == '+' else (255, 120, 110))
    R.ende(24.3 * B, y=930, dunkel=.5, f=f, g=112, sp=-3)
    R.fuer('t', wort={'things we added lately': 'reading our own patch notes'}, ende=dict(frage='what should we add next?'))
    R.fuer('y', wort={'things we added lately': 'what is new'}, stil=dict(betont=('patch', 'brooms', 'caves', 'jump', 'revive', 'divine', 'space')), ende=dict(knopf='COMMENT WHAT WE ADD NEXT')); R.cover = 4.5 * B; return R
if __name__ == '__main__': los('s40', reel, stueck)

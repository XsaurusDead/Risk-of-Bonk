import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from reel import *
BPM = 134; B = 60 / BPM; NB = 35; f = 'bricolage-grotesque-800'
Z = [('fly past a pyramid', 'd_seite', 0, 60), ('wake up a spore king', 'g_koenigin', 46, 110), ('summon a leviathan', 'de_levi', 60, 128), ('get judged by a pig', 'w1k_auge', 0, 58), ('visit a village of igloos', 'o2_iglu', 0, 43), ('save your friend', 'r1_koop', 100, 190), ('get lost underground', 'm3_hin', 10, 70)]
def stueck(): return G.ukg(NB, BPM, 'a', 485, 'dur', (0, 3, 5, 4), 3, 31)
def reel():
    R = Reel(48, NB * B, look='satt', glut=.06, vig=.7)
    kette(R, B, [(0, 3, 'd_loop', 40, 84)] + [(3 + i * 4, 7 + i * 4, n, a, b, dict(u=('whip', 'zoom', 'whipl', 'hoch')[i % 4], s=16)) for i, (_, n, a, b) in enumerate(Z)] + [(31, NB, 'd_crew', 20, 80)])
    R.text('things to do instead', 0, 3 * B, 320, f=f, g=94, sp=-3, art='cut', aus=0); R.text('of scrolling', 0, 3 * B, 430, f=f, g=94, sp=-3, art='cut', aus=0); [R.text(f'{i + 1}. {t}', (3 + i * 4) * B, (7 + i * 4) * B, 330, f=f, g=80, sp=-3, art='pop', ein=.12, aus=.04) for i, (t, *_r) in enumerate(Z)]
    R.ende(31.3 * B, y=930, dunkel=.5, f=f, g=128, sp=-3); R.fuer('t', ende=dict(frage='ok back to scrolling')); R.fuer('y', stil=dict(betont=('instead', '1.', '2.', '3.', '4.', '5.', '6.', '7.')), ende=dict(knopf='LIKE IF YOU STAYED')); R.cover = 1 * B; return R
if __name__ == '__main__': los('s48', reel, stueck)

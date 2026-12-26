import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from reel import *
BPM = 100; B = 60 / BPM; NB = 30; f = 'cinzel-900'
Z = [(2, 'o1_burg', 0, 43), (4, 'o2_burg', 0, 43), (6, 'o3_gruft', 0, 43), (8, 'd_kolosse', 0, 43), (10, 'o5_halle', 0, 43)]
def stueck(): return G.kino(NB, BPM, 'd', 501, 'moll', (0, 5, 2, 6), 12, 26)
def reel():
    R = Reel(50, NB * B, look='kino', glut=.09, vig=.95, korn=4)
    k = [(0, 2, 'de_baum', 4, 34)] + [(t, t + 2, n, a, b, dict(u='schwarz') if t == 2 else {}) for t, n, a, b in Z]
    k += [(12 + i, 13 + i, n, a, a + 18, dict(s=16)) for i, (n, a) in enumerate((('de_knall', 84), ('w1e_boss', 34), ('m1_crew', 50), ('w4_boss', 34), ('de_walh', 100), ('w2e_kampf', 60), ('d_loop', 40), ('w5_atem', 30), ('r1_koop', 140), ('w3e_boss', 34), ('de_levi', 80), ('w5e_boss', 34)))] + [(24, 26, 'm1_crew', 60, 108), (26, NB, 'de_baum', 60, 110)]
    kette(R, B, k); R.text('draw a rune', 0, 2 * B, 330, f=f, g=96, art='cut', aus=.1); R.text('five worlds', 4 * B, 8 * B, 330, f=f, g=96, art='fade', ein=.4, aus=.3); R.text('one spellbook', 8 * B, 12 * B, 330, f=f, g=96, art='fade', ein=.4, aus=.1); R.text('up to four friends' if 0 else 'one to four mages', 24 * B, 26 * B, 330, f=f, g=80, art='pop', ein=.2, aus=.05)
    R.ende(26.3 * B, y=930, dunkel=.55, f=f, g=112); R.fuer('t', wort={'draw a rune': 'you draw a rune', 'five worlds': 'and this happens'}, ende=dict(frage='would you play this?')); R.fuer('y', stil=dict(betont=('rune', 'five', 'one')), ende=dict(knopf='SUBSCRIBE FOR LAUNCH')); R.cover = 13.5 * B; return R
if __name__ == '__main__': los('s50', reel, stueck)

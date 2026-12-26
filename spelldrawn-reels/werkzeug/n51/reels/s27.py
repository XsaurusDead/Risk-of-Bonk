import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from reel import *
BPM = 138; B = 60 / BPM; NB = 36; f = 'syne-800'
Z = [('e3_prisma', (26, 86)), ('e3_strahl', (20, 74)), ('e3_klingen', (40, 110)), ('e3_schreck', (26, 84)), ('e3_donner', (20, 74))]
def stueck():
    S = G.wave_(NB, BPM, 'e', 272, 'phd', (0, 1, 0, 5), 4, 31); [S.setz('sfx', 4 + i * 5.4, X.rune_fest((880, 988, 1175, 1318, 1480)[i], .9), .9) for i in range(5)]; return S
def reel():
    R = Reel(27, NB * B, look='kalt', glut=.14, vig=1.0)
    k = [(0, 4, 'o3_dom', 0, 40)]
    for i, (n, (a, b)) in enumerate(Z): t = 4 + i * 5.4; k += [(t, t + 1.4, n, 4, 24, dict(u='blitz' if 0 else 'whip')), (t + 1.4, t + 5.4, n, a, b, dict(s=22))]
    k.append((31, NB, 'e3_klingen', 90, 119, dict(s=20))); kette(R, B, k)
    R.text('5 spells', 0, 2 * B, 330, f=f, g=128, sp=-3, art='cut', aus=0); R.text('0 quiet ones', 2 * B, 4 * B, 330, f=f, g=128, sp=-3, art='pop', ein=.12, aus=0)
    R.ende(31.3 * B, y=930, dunkel=.55, f=f, g=120, sp=-3)
    R.fuer('t', wort={'5 spells': '5 spells, sound on', '0 quiet ones': 'none of them quiet'}, plus=[dict(text='you draw every single one by hand', t0=9.6 * B, t1=14.6 * B, y=420)], ende=dict(frage='favourite one?'))
    R.fuer('y', wort={'5 spells': '5 VR spells'}, plus=[dict(text='you draw these by hand', t0=9.6 * B, t1=14.6 * B, y=420)], stil=dict(betont=('5', '0', 'hand')), ende=dict(knopf='SUBSCRIBE FOR MORE MAGIC'))
    R.cover = 17 * B; return R
if __name__ == '__main__': los('s27', reel, stueck)

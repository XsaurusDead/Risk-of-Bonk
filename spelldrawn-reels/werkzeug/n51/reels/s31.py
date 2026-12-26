import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from reel import *
BPM = 170; B = 60 / BPM; NB = 46; f = 'syne-800'
Z = [('e5_blizzard', (30, 90)), ('e5_lawine', (24, 84)), ('e5_eis', (26, 84)), ('e5_levi', (50, 124))]
def stueck():
    S = G.dnb(NB, BPM, 'g', 311, 'moll', (0, 5, 2, 6), 6, 42, hell=True); [S.setz('sfx', 6 + i * 9, X.eis(1.0, 30), .9) for i in range(4)]; return S
def reel():
    R = Reel(31, NB * B, look='satt', glut=.08, vig=.85)
    k = [(0, 6, 'm5_hin', 10, 60)]
    for i, (n, (a, b)) in enumerate(Z): t = 6 + i * 9; k += [(t, t + 2, n, 4, 24, dict(u='whip')), (t + 2, t + 5.5, n, a, (a + b) // 2, dict(s=24)), (t + 5.5, t + 9, n, (a + b) // 2, b, dict(z=(1.18, 1.3), s=14))]
    k.append((42, NB, 'm5_vor', 10, 60)); kette(R, B, k)
    R.text('"when hell', 0, 3 * B, 330, f=f, g=112, sp=-3, art='cut', aus=0); R.text('freezes over"', 0, 3 * B, 450, f=f, g=112, sp=-3, art='cut', aus=0); R.text('ok, give us 10 seconds', 3 * B, 6 * B, 390, f=f, g=74, sp=-2, art='pop', ein=.12, aus=0)
    for i in range(4): a = 6 + i * 9; R.text(f'{(400, 90, -10, -80)[i]}°', (a + 2) * B, (a + 9) * B, 330, f=f, g=170, sp=-3, art='pop', ein=.12, aus=.04, farb=[(255, 140, 80), (255, 214, 140), (190, 230, 255), (130, 205, 255)][i])
    R.ende(42.4 * B, y=930, dunkel=.5, f=f, g=118, sp=-3)
    R.fuer('t', wort={'"when hell': 'we will release a VR game' if 0 else 'she said: "when hell'}, ende=dict(frage='so what did you promise?'))
    R.fuer('y', stil=dict(betont=('hell', 'freezes', '10', '400', '90', '-10', '-80')), ende=dict(knopf='LIKE BEFORE IT MELTS'))
    R.cover = 38 * B; return R
if __name__ == '__main__': los('s31', reel, stueck)

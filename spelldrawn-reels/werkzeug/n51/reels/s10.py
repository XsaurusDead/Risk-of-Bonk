import sys; sys.path.insert(0, __file__.rsplit('/', 2)[0])
from reel import *
BPM = 138; B = 60 / BPM; NB = 38; f = 'jetbrains-mono-700'
def stueck():
    S = G.techno(NB, BPM, 'e', 103, 'phr', (0, 0, 1, 0), 8, 32); [S.setz('sfx', b, X.klick(2100), .5) for b in np.arange(0, 7.5, .5)]; S.setz('sfx', 4.5, X.wusch(1.5, 200, 5000), .45); S.setz('gross', 16, X.einschlag(1.4, 34), .8); return S
def reel():
    R = Reel(10, NB * B, look='mild', glut=0, vig=.8, korn=4)
    kette(R, B, [(0, 4, 'w4_boss', 0, 34), (4, 8, 'w4_auge', 0, 40, dict(z=(1.0, 1.08))), (8, 14, 'w4_boss', 34, 98, dict(s=30)), (14, 20, 'w4_kampf', 6, 66, dict(u='zoom', s=18)), (20, 26, 'w4_kampf', 66, 120, dict(s=18)), (26, 32, 'w4_kampf', 120, 148, dict(s=18)), (32, NB, 'w4_auge', 30, 59, dict(s=28))])
    z = [('> boss 4 of 5', 0, 8), ('> hp: 2400', 1, 8), ('> armor: gold', 2, 8), ('> weak spot: ???', 3, 8)]
    for i, (t, a, b) in enumerate(z): R.text(t, a * B, b * B, 310 + 92 * i, f=f, g=62, art='pop', ein=.12, aus=.05, kasten=((12, 14, 22), 10, 24, 6))
    R.text('good luck', 8 * B, 14 * B, 330, f=f, g=96, art='pop', ein=.15, aus=.05, kasten=((12, 14, 22), 12, 30, 8))
    R.ende(32.4 * B, y=930, dunkel=.55, f='jetbrains-mono-700', g=116, sp=-2)
    R.fuer('t', wort={'> boss 4 of 5': 'boss 4 of 5', '> hp: 2400': '2400 HP', '> armor: gold': 'solid gold armor', '> weak spot: ???': 'weak spot: no idea', 'good luck': 'good luck lol'}, ende=dict(frage='how do you beat this one?'))
    R.fuer('y', wort={'> boss 4 of 5': 'boss 4 of 5', '> hp: 2400': '2400 HP', '> armor: gold': 'gold armor', '> weak spot: ???': 'weak spot: ???'}, stil=dict(betont=('boss 4', '2400 HP', 'gold', '???', 'good luck'), g=78), ende=dict(knopf='SUBSCRIBE FOR BOSS 5'))
    R.cover = 11 * B; return R
if __name__ == '__main__': los('s10', reel, stueck)

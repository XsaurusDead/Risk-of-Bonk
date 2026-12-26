import sys; sys.path.insert(0, __file__.rsplit('/', 2)[0])
from reel import *
BPM = 132; B = 60 / BPM; NB = 34; f = 'big-shoulders-display-800'
RG = [('COMMON', 8.0, '10%', (196, 196, 200)), ('RARE', 9.5, '7%', (104, 168, 255)), ('EPIC', 11.5, '4%', (196, 120, 255)), ('LEGENDARY', 14.0, '1%', (255, 176, 64)), ('MYTHIC', 17.0, '0.5%', (255, 84, 96)), ('DIVINE', 21.0, '0.1%', (255, 236, 160))]
def stueck():
    S = G.ukg(NB, BPM, 'a', 41, 'moll', (0, 5, 3, 4), 4, 28); K = S.K; S.spur('ding', -19, h=.35, e=.2)
    for i in range(6): S.setz('ding', 4 + i * 3, X.rune_fest(440 * 2 ** (i * 2 / 12), .6), .7 + .05 * i); S.setz('sfx', 4 + i * 3 - .3, X.wusch(.35, 500, 7000), .5)
    S.setz('sfx', 19, X.glanz(1318, 9, 1.4), .8); S.setz('sfx', 31, X.wusch(1.36, 300, 7000), .55); S.setz('ding', 28, X.gross(1.5) if hasattr(X, 'gross') else X.glanz(660, 9, 2.6), .5); return S
def reel():
    R = Reel(4, NB * B, look='satt', glut=.05, vig=.7)
    L = [(0, 4, 'd_goett', 2, 46, dict(z=(1.12, 1.0)))] + [(4 + i * 3, 7 + i * 3, 'd_raenge', i * 12, i * 12 + 11.4, dict(z=(1.0, 1.05), s=10 + 3 * i, u='whip')) for i in range(6)] + [(22 + i * .6, 22.6 + i * .6, 'd_goett', i * 10, i * 10 + 8, dict(z=(1.08, 1.0))) for i in range(10)] + [(28, NB, 'd_crew', 56, 106, dict(z=(1.0, 1.1), s=22))]
    kette(R, B, L)
    R.text('every broom', 0, 4 * B, 1010, f=f, g=132, sp=0, art='cut', aus=0); R.text('ranked by speed', 0, 4 * B, 1135, f=f, g=132, sp=0, art='cut', aus=0)
    for i, (n, v, c, fb) in enumerate(RG):
        a, b = (4 + i * 3) * B, (7 + i * 3) * B; R.text(n, a, b, 300, f=f, g=150, sp=2, art='pop', ein=.16, aus=.05, farb=fb, fest=0); R.text(f'{v:g} m/s', a + .1, b, 1080, f=f, g=126, sp=0, art='pop', ein=.16, aus=.05); R.text(f'drop chance {c}', a + .2, b, 1180, f='inter-tight-700', g=50, art='fade', ein=.12, aus=.05)
    R.text('10 divine skins', 22 * B, 28 * B, 1130, f=f, g=126, sp=0, art='pop', ein=.16, aus=.05)
    R.ende(28.5 * B, y=930, dunkel=.55, f=f, g=170, sp=2)
    R.fuer('t', wort={'every broom': 'ranking our brooms', 'ranked by speed': 'by how fast they go'}, ende=dict(frage='what would you name yours?'))
    R.fuer('y', wort={'every broom': 'every broom', 'ranked by speed': 'ranked'}, stil=dict(betont=('ranked', 'm/s', '10 divine')), ende=dict(knopf='LIKE FOR DIVINE'))
    R.cover = 19.8 * B; return R
if __name__ == '__main__': los('s04', reel, stueck)

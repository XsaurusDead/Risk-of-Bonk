import sys; sys.path.insert(0, __file__.rsplit('/', 2)[0])
from reel import *
BPM = 174; B = 60 / BPM; NB = 46; f = 'instrument-serif-400-italic'
def stueck():
    S = G.dnb(NB, BPM, 'd', 63, 'dor', (0, 3, 5, 4), 12, 40, hell=False); S.setz('sfx', 0, X.wind(5), .5); [S.setz('sfx', b * 1., X.wusch(.7, 300, 6000), .5) for b in (11, 19, 26, 33)]; return S
def reel():
    R = Reel(6, NB * B, look='satt', glut=.05, vig=.6)
    R.clip(0, NB * B, 'd_pov', [(0, 25, 'lin'), (11 * B, 50, 'rein'), (18 * B, 84, 'raus'), (26 * B, 116), (34 * B, 164, 'rein'), (40 * B, 192, 'raus'), (NB * B, 206)], z=[(0, 1.02), (12 * B, 1.0), (NB * B, 1.04)])
    for b in (12, 26, 34): R.punch(b * B, .08).stoss(b * B, 10, .3)
    R.text('one take', 0, 12 * B, 1010, f=f, g=150, art='cut', aus=.2); R.text('no loading screen', 0, 12 * B, 1140, f=f, g=104, art='cut', aus=.2)
    R.text('over the city', 14 * B, 24 * B, 1140, f=f, g=112, art='fade', ein=.25); R.text('over the top', 34 * B, 39 * B, 1140, f=f, g=112, art='fade', ein=.2)
    R.ende(40.5 * B, y=930, dunkel=.4, f='instrument-serif-400', g=150, sp=2, art='fade')
    R.fuer('t', wort={'one take': 'POV: you skip the fight', 'no loading screen': 'and just go flying'}, ende=dict(frage='where would you land?'))
    R.fuer('y', wort={'one take': 'one take', 'no loading screen': 'zero loading screens'}, stil=dict(betont=('one take', 'zero', 'city', 'top')), ende=dict(knopf='SUBSCRIBE TO FLY'))
    R.cover = 20 * B; return R
if __name__ == '__main__': los('s06', reel, stueck)

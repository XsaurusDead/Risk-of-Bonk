import sys; sys.path.insert(0, __file__.rsplit('/', 2)[0])
from reel import *
BPM = 138; B = 60 / BPM; NB = 36; f = 'dela-gothic-one-400'
def stueck():
    S = G.phonk(NB, BPM, 'd#', 52, 'phr', (0, 0, 1, 0), 4, 30); [S.setz('sfx', b, X.klick(1500), .5) for b in range(4, 30)]; return S
def reel():
    R = Reel(5, NB * B, look='satt', glut=.05, vig=.8, korn=4)
    R.clip(0, 4 * B, 'd_zehn', [(0, 0), (4 * B, 7.4)], z=[(0, 1.25), (4 * B, 1.0)])
    b = 4
    for i in range(10): kette(R, B, [(b, b + 1, 'd_zehn', i * 8, i * 8 + 7, dict(z=(1.1, 1.0), s=12))]); b += 1
    for i in range(16): kette(R, B, [(b, b + 1, 'd_kleid', i * 8, i * 8 + 7, dict(z=(1.1, 1.0), s=12, spiegel=i // 4 % 2 == 1))]); b += 1
    for i in range(12): kette(R, B, [(26 + i / 3, 26 + (i + 1) / 3, 'd_zehn' if i % 2 else 'd_kleid', (i * 8 if i % 2 else i * 8 + 32) % 80, (i * 8 if i % 2 else i * 8 + 32) % 80 + 3)]) if b < 27 or 1 else 0
    R.clips = [c for c in R.clips if not (c.name == 'd_kleid' and 26 * B - .01 <= c.t0 < 30 * B and c.t1 - c.t0 > .9 * B)]
    kette(R, B, [(30, NB, 'd_zehn', 72, 79, dict(z=(1.0, 1.1), s=22))])
    R.text('new outfit', 0, 4 * B, 1040, f=f, g=104, art='cut', aus=0); R.text('every beat', 0, 4 * B, 1150, f=f, g=104, art='cut', aus=0)
    R.text('10 mages', 4 * B, 14 * B, 1150, f=f, g=100, art='pop', ein=.15, aus=.05); R.text('60 skins', 14 * B, 26 * B, 1150, f=f, g=100, art='pop', ein=.15, aus=.05); R.text('0 bad ones', 26 * B, 30 * B, 1150, f=f, g=100, art='pop', ein=.15, aus=.05)
    R.ende(30.5 * B, y=930, dunkel=.55, f=f, g=116, sp=0)
    R.fuer('t', wort={'new outfit': 'pausing to pick', 'every beat': 'my main'}, ende=dict(frage='screenshot = your main'))
    R.fuer('y', wort={'new outfit': 'pause = your main', 'every beat': None}, stil=dict(betont=('10', '60', '0', 'pause')), ende=dict(knopf='SUBSCRIBE FOR MORE'))
    R.cover = 9.5 * B; return R
if __name__ == '__main__': los('s05', reel, stueck)

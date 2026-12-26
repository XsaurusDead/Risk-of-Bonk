import sys; sys.path.insert(0, __file__.rsplit('/', 2)[0])
from reel import *
BPM = 150; B = 60 / BPM; SEG = 6; NB = 5 * SEG + 5
GOTT = [('de_levi', 'LEVIATHAN', 38, [(0, 34), (4 * B, 88)]), ('de_auge', 'EYE OF THE GODS', 38, [(0, 34), (4 * B, 92)]), ('de_baum', 'WORLD TREE', 38, [(0, 34), (4 * B, 92)]), ('de_walh', 'VALHALLA', 38, [(0, 34), (4 * B, 96)]), ('de_knall', 'BIG BANG', 38, [(0, 34, 'rein'), (1.2 * B, 78), (4 * B, 140)])]
def stueck():
    S = Stueck(BPM, NB * B, 33, t60=2.2, ziel='modern', lu=-12); K = S.K
    S.spur('kick', -14).spur('sn', -16, h=.25).spur('hat', -27, h=.05).spur('bass', -13, sc=.35, k=1.4).spur('chor', -18, h=.4, sc=.25, lo=160).spur('blech', -18, h=.3, sc=.3, lo=110).spur('str', -22, h=.3, sc=.3, lo=200).spur('rune', -19, h=.4, e=.15).spur('sfx', -16, h=.2).spur('gross', -13, h=.3)
    r = 'd1'; sk = 'hm'; prog = [0, 5, 3, 6, 0]
    EL = [lambda: X.wasser(1.5), lambda: X.feuer(1.4), lambda: X.glanz(1174.7, 9, 1.6), lambda: X.donner(2.2), lambda: X.explosion(3.0)]
    for t in range(5):
        b = t * SEG; g = prog[t]; hoch = 587.33 * 2 ** ([0, 1, 3, 5, 7][t] / 12)
        S.setz('rune', b + .05, X.rune_zug(1.25 * B, hoch * .5, .8), .9); S.setz('sfx', b + .4, K.steig(1.5 * B, 300, 8000), .55); S.setz('rune', b + 1.45, X.rune_fest(hoch, .7), .8)
        for i in range(6): S.setz('str', b + i * .25, K.streich([st('d4', sk, g + i)], .2 * B, kurz=True), .5 + .08 * i)
        d = b + 2; S.setz('gross', d, K.wucht(2.0, 34, 3), 1); S.setz('gross', d, X.einschlag(1.4, 36), .7); S.setz('sfx', d, EL[t](), .8); S.setz('sfx', d, K.crash(.9), .4)
        S.muster('kick', d, 'x.....x...x..x..' if t % 2 == 0 else 'x..x......x...x.', K.kick('trap')); S.muster('sn', d, '........x.......' if t < 4 else '........x...x.xx', K.snare('gross')); S.muster('hat', d, 'x-x-x-xxx-x-xoxo', K.hat(.03))
        for p, l, n in ((0, 5, 0), (6, 4, 0), (10, 3, 1 if t % 2 else -2), (13, 3, 0)): S.setz('bass', d + p / 4, K.b808(st(r, sk, g % 7) + (12 if p == 13 else 0) + (st('d1', sk, max(0, n)) - m_('d1') if n > 0 else 0), l / 4 * B, 3.0))
        S.setz('chor', d, K.chor(akk('d4', sk, g, 3), 3.9 * B, 'a' if t % 2 else 'o', a=.03, r=.25), 1); S.setz('blech', d, K.blech(akk('d3', sk, g, 3), 1.6 * B), 1); S.setz('blech', d + 2.5, K.blech(akk('d3', sk, g + 1, 3), 1.2 * B), .8)
    e = 5 * SEG; S.setz('gross', e, K.wucht(2.6, 28, 3), 1); S.setz('chor', e, K.chor(akk('d4', sk, 0, 4), 3 * B, 'a', a=.02, r=1.2), 1.1); S.setz('blech', e, K.blech(akk('d3', sk, 0, 4), 3 * B, r=.9), 1); S.setz('bass', e, K.b808(st(r, sk, 0), 4 * B, 2.6)); S.setz('rune', e + 1, X.rune_fest(587.33, 1.5), .6)
    return S
def m_(x): return beat.m(x)
def reel():
    R = Reel(2, NB * B, look='satt', glut=.1, vig=.8); f = 'big-shoulders-display-900'
    for t, (n, name, _, wirk) in enumerate(GOTT):
        a = t * SEG * B; R.clip(a, a + 2 * B, n, [(0, 4), (1.5 * B, 30), (2 * B, 33)], z=[(0, 1.0), (2 * B, 1.1, 'lin')], oy=.42); R.clip(a + 2 * B, a + SEG * B, n, wirk, z=[(0, 1.14, 'raus'), (1.5 * B, 1.0), (4 * B, 1.05)])
        R.stoss(a + 2 * B, 30, .4).punch(a + 2 * B, .09).split(a + 2 * B, 20); R.ueber(a, 'glitch' if t else 'zoom', .1, .8 if t else 0)
        R.text(f'{t + 1}', a + 2 * B, a + SEG * B, 250, f=f, g=150, sp=0, art='pop', ein=.2, aus=.04, farb=(255, 214, 110)); R.text(name, a + 2 * B, a + SEG * B, 385, f=f, g=128 if len(name) < 13 else 112, sp=2, art='pop', ein=.2, aus=.04)
    R.text('5 runes.', 0, 2 * B, 250, f=f, g=150, sp=1, art='cut', aus=0); R.text('5 gods.', 0, 2 * B, 385, f=f, g=150, sp=1, art='cut', aus=0, farb=(255, 214, 110))
    e = 5 * SEG * B; R.clip(e, NB * B, 'de_knall', [(0, 128), (5 * B, 149)], z=[(0, 1.05), (5 * B, 1.14)]); R.stoss(e, 24, .4)
    R.ende(e, y=930, dunkel=.62, f=f, g=170, sp=2, fu='inter-tight-600', gu=46); R.cover = 2.9 * B + .3
    R.fuer('t', wort={'5 runes.': '5 runes = 5 gods', '5 gods.': 'you draw them by hand'}, plus=[dict(text='number 5 is not okay', t0=(3 * SEG + .2) * B, t1=(3 * SEG + 2) * B, y=520)], ende=dict(frage='1, 2, 3, 4 or 5?'))
    R.fuer('y', wort={'5 runes.': 'draw a rune', '5 gods.': 'get a god'}, stil=dict(betont=('rune', 'god')), plus=[dict(text='wait for number 5', t0=(2 * SEG + .2) * B, t1=(2 * SEG + 2) * B, y=520)], ende=dict(knopf='LIKE + SUBSCRIBE'))
    return R
if __name__ == '__main__': los('s02', reel, stueck)

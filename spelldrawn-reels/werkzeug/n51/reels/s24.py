import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from reel import *
BPM = 60; B = 60 / BPM; NB = 15; f = 'special-elite-400'
def stueck():
    S = Stueck(BPM, NB * B, 241, t60=3.0, ziel='modern', lu=-14.5); K = S.K
    S.spur('tief', -17).spur('sfx', -14, h=.3).spur('gross', -11, h=.3).spur('str', -20, h=.45).spur('kick', -13).spur('hat', -26)
    S.setz('tief', 0, X.leere(8.5, 36.7), 1); [S.setz('sfx', b, X.klick(1900 + 130 * (i % 3)), .25 + .05 * i) for i, b in enumerate((1.2, 1.35, 2.6, 2.72, 2.84, 4.1, 4.2, 4.3, 4.4, 5.3, 5.38, 5.46, 5.54, 5.62, 5.7))]
    [S.setz('gross', b, X.herz(), .5) for b in (3, 4, 5, 5.6, 6.1, 6.5)]; S.setz('sfx', 1.9, X.stein(.9), .5); S.setz('sfx', 5.6, K.steig(1.3 * B, 200, 9000), .8)
    S.setz('gross', 7, K.wucht(2.4, 30, 3), 1.3); S.setz('gross', 7, X.einschlag(1.8, 34), 1); S.setz('str', 7, K.streich(akk('c4', 'phr', 1, 4), 1.2 * B), 1.2)
    for i in range(20): S.setz('str', 8 + i * .25, K.streich([st('c4', 'phr', (0, 1, 0, 4)[i % 4])], .2 * B, kurz=True), .8)
    for i in range(10): S.setz('kick', 8 + i * .5, K.kick('hart') if 0 else K.kick('trap'), 1 if i % 2 == 0 else .6)
    S.setz('gross', 13, K.wucht(2.2, 28, 3), 1); return S
def reel():
    R = Reel(24, NB * B, look='kalt', glut=.05, vig=1.0, korn=6)
    kette(R, B, [(0, 2.4, 'o3_dom', 0, 36), (2.4, 4.8, 'o3_schmiede', 0, 36), (4.8, 7, 'w3k_fall', 0, 34), (7, 9, 'w3k_fall', 34, 70, dict(s=44)), (9, 11, 'w3k_kampf', 10, 70, dict(s=20)), (11, 13, 'w3k_kampf', 70, 130, dict(s=20)), (13, NB, 'w3k_auge', 20, 59, dict(s=24))])
    R.text('rule 1: stay quiet', 0, 2.4, 330, f=f, g=80, art='tipp', ein=.8, aus=.1); R.text('rule 2: stay together', 2.4, 4.8, 330, f=f, g=80, art='tipp', ein=.8, aus=.1); R.text('rule 3: do not look up', 4.8, 7, 330, f=f, g=80, art='tipp', ein=.8, aus=0)
    R.text('YOU LOOKED UP', 7, 9, 330, f=f, g=112, art='cut', aus=0); R.ende(13.1, y=930, dunkel=.5, f=f, g=112)
    R.fuer('t', wort={'rule 1: stay quiet': 'rules for the mine: 1. be quiet', 'rule 2: stay together': '2. stay together', 'rule 3: do not look up': '3. do NOT look up'}, ende=dict(frage='you looked up'))
    R.fuer('y', stil=dict(betont=('rule', 'not', 'up')), ende=dict(knopf='SUBSCRIBE. QUIETLY.'))
    R.cover = 7.8; return R
if __name__ == '__main__': los('s24', reel, stueck)

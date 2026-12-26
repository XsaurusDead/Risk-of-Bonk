import sys; sys.path.insert(0, __file__.rsplit('/', 2)[0])
from reel import *
BPM = 142; B = 60 / BPM; NB = 34
def stueck():
    S = Stueck(BPM, NB * B, 21, t60=1.5, ziel='modern', lu=-11.5); K = S.K
    S.spur('kick', -13).spur('clap', -17, h=.15).spur('hat', -26, h=.05).spur('bass', -14, sc=.45, k=1.2).spur('stab', -18, h=.25, e=.2, sc=.5, lo=180).spur('lead', -19, h=.3, e=.25, sc=.3, lo=250).spur('vox', -22, h=.4, e=.2, sc=.3).spur('sfx', -17, h=.2).spur('gross', -14, h=.25)
    r = 'f#1'; sk = 'moll'; prog = [0, 5, 2, 6]
    # Auftakt: gefilterte Akkorde und Anlauf
    for i, p in enumerate((0, 1.5, 3)): S.setz('stab', p, K.supersaw(akk('f#3', sk, prog[0], 4), .45 * B, fc=1400 + 900 * i, umf=1500), .8)
    S.setz('sfx', 0, X.wusch(.9, 300, 6000), .7); S.setz('sfx', 2, K.steig(2 * B, 300, 9000), .8); S.setz('gross', 0, K.wucht(1.2, 38), .7); S.setz('clap', 3.5, K.clap(), .8); S.setz('kick', 3.75, K.kick('trap'), .6)
    # Drop: Jersey-Club-Kick
    club = 'x...x...x..x..x.'
    for t in range(6):
        b = 4 + 4 * t; g = prog[t % 4]
        S.muster('kick', b, club if t % 2 == 0 else 'x...x...x.x.x.x.', K.kick('trap')); S.muster('clap', b, '....x.......x...', K.clap()); S.muster('hat', b, 'x-x-x-xox-x-x-xx', K.hat(.03)); S.muster('hat', b, '..x...x...x...x.', K.ohat(.09), v=.6)
        for p, l in ((0, 3), (4, 2), (7, 2), (10, 3), (14, 2)): S.setz('bass', b + p / 4, K.b808(st(r, sk, g) + (12 if p == 14 else 0), l / 4 * B, 2.6), 1)
        for p in (0, 3, 6, 11): S.setz('stab', b + p / 4, K.supersaw(akk('f#3', sk, g, 4, lage=t % 2), .3 * B, fc=4200, umf=3000), .9 if p in (0, 6) else .65)
    M = [(7, 2), (9, 2), (11, 3), (9, 1), (7, 2), (6, 2), (4, 4), (4, 2), (6, 2), (7, 3), (6, 1), (4, 2), (2, 2), (1, 4)]
    for w in range(3): S.melo('lead', 4 + 8 * w, [(st('f#3', sk, n), l) for n, l in M], lambda n, d: K.pluck(n, max(.16, d * .8), umf=6500, ta=.09), .9)
    for t in range(6): S.setz('vox', 4 + 4 * t, K.chor(akk('f#4', sk, prog[t % 4], 3), 3.6 * B, 'a', a=.04, r=.3), .7)
    for b in (4, 12, 20): S.setz('gross', b, K.wucht(1.1, 34), .8); S.setz('sfx', b, K.crash(.7), .4)
    for b in (7.6, 11.6, 15.6, 19.6, 23.6): S.setz('sfx', b, X.wusch(.45, 500, 7000, 1), .65)
    # Schluss
    S.setz('kick', 28, K.kick('trap')); S.setz('gross', 28, K.wucht(2.4, 30, 3), 1.1); S.setz('stab', 28, K.supersaw(akk('f#3', sk, 0, 5), 2.2 * B, fc=5200, r=1.2), 1); S.setz('vox', 28, K.chor(akk('f#4', sk, 0, 4), 3 * B, 'a', a=.02, r=1.2), 1); S.setz('bass', 28, K.b808(st(r, sk, 0), 4 * B, 2.4), 1); S.setz('sfx', 28, K.crash(1.3), .5); S.setz('lead', 29, K.glocke(st('f#5', sk, 0), 1.2), .5)
    return S
def reel():
    R = Reel(1, NB * B, look='satt', glut=.05, vig=.7)
    f = 'inter-tight-900'
    R.clip(0, 4 * B, 'd_vorn', [(0, 6), (4 * B, 52)], z=[(0, 1.0), (4 * B, 1.06)])
    P = [(4, 6, 'd_crew', [(0, 15), (2 * B, 50)]), (6, 8, 'd_seite', [(0, 8), (2 * B, 38)]), (8, 10, 'd_steil', [(0, 0, 'rein'), (2 * B, 50)]), (10, 12, 'd_steil', [(0, 50), (2 * B, 78)]),
         (12, 14, 'd_drei', [(0, 14), (2 * B, 46)]), (14, 16, 'd_loop', [(0, 6, 'raus'), (2 * B, 50)]), (16, 18, 'd_loop', [(0, 52), (2 * B, 92)]), (18, 20, 'd_seite', [(0, 42), (2 * B, 76)]),
         (20, 24, 'd_crew', [(0, 50, 'raus'), (4 * B, 106)]), (24, 26, 'd_vorn', [(0, 46), (2 * B, 78)]), (26, 28, 'd_drei', [(0, 50), (2 * B, 78)]), (28, NB, 'd_loop', [(0, 40), (6 * B, 98)])]
    for a, b, n, q in P: R.clip(a * B, b * B, n, q)
    R.text('we added', .0, 4 * B - .02, 1040, f='inter-tight-800', g=92, sp=-2, art='cut', aus=0); R.text('flying brooms', .0, 4 * B - .02, 1150, f=f, g=128, sp=-4, art='cut', aus=0)
    R.text('solo', 6 * B, 8 * B, 1180, f=f, g=120, sp=-3, art='pop', ein=.18, aus=.05); R.text('or with your squad', 12 * B, 16 * B, 1180, f=f, g=96, sp=-3, art='pop', ein=.18, aus=.05)
    R.text('over every world', 20 * B, 24 * B, 1180, f=f, g=104, sp=-3, art='pop', ein=.18, aus=.05); R.text('yes, that one is a dragon', 24 * B, 26 * B, 1190, f=f, g=78, sp=-2, art='pop', ein=.15, aus=.05)
    for b, a in ((4, 'zoom'), (8, 'hoch'), (12, 'whip'), (14, 'whipl'), (18, 'zoom'), (20, 'whip'), (26, 'whipl'), (28, 'zoom')): R.ueber(b * B, a, .13, .8)
    for b in (4, 8, 12, 16, 20, 28): R.stoss(b * B, 16, .25).punch(b * B, .06)
    for b in (4, 20): R.split(b * B, 16)
    R.ende(29 * B, y=930, dunkel=.5); R.cover = 1.1
    R.fuer('t', wort={'we added': 'we put flying brooms', 'flying brooms': 'in our VR game', 'solo': 'fly solo', 'yes, that one is a dragon': 'this one is a dragon'}, ende=dict(frage='which broom are you taking?'))
    R.fuer('y', wort={'we added': 'our VR game has', 'solo': 'fly solo', 'or with your squad': 'or with 3 friends', 'yes, that one is a dragon': 'one is a dragon'}, stil=dict(betont=('flying brooms', 'solo', '3 friends', 'every world', 'dragon')), plus=[dict(text="like if you'd fly this", t0=16 * B, t1=20 * B, y=1130)])
    return R
if __name__ == '__main__': los('s01', reel, stueck)

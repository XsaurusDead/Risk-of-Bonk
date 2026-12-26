import sys; sys.path.insert(0, __file__.rsplit('/', 2)[0])
from reel import *
D = 15.6
T_ = dict(gang=2.7, halle=5.5, koen=8.0, wach=10.4, aus=12.9)
def stueck():
    S = Stueck(60, D, 44, t60=3.2, damp=3800, ziel='kino', lu=-14); K = S.K
    S.spur('wind', -27).spur('drohn', -21, h=.3).spur('schritt', -22, h=.35).spur('herz', -21).spur('klick', -25, h=.6, e=.2).spur('sfx', -17, h=.3).spur('gross', -11, h=.35).spur('chor', -23, h=.6).spur('str', -20, h=.4, lo=200)
    S.setz('wind', 0, X.wind(6.5), 1); S.setz('drohn', 0, X.leere(11, 41.2), .8); S.setz('drohn', 5.5, X.leere(5.5, 38.9), .7)
    for i, t in enumerate(np.arange(.35, 8.0, .52)): S.setz('schritt', t, X.schritt('sand'), .9 - .02 * i, p=(-.15, .15)[i % 2])
    for t in (3.4, 4.7, 6.3, 7.1, 7.5, 8.4, 8.75, 9.0): S.setz('klick', t, X.stein(.5) if t < 7 else X.holz(.12, 420), .5, p=(t * 7 % 2) - 1)
    for i in range(9): S.setz('herz', 6.0 + sum([.95 - .06 * k for k in range(i)]), X.herz(), .5 + .06 * i)
    S.setz('str', 8.0, K.streich([beat.m('d5'), beat.m('d#5')], 2.3, a=1.8, r=.05), .8); S.setz('chor', 5.5, K.chor([beat.m('d3'), beat.m('g#3')], 4.6, 'o', a=2.5, r=.1), .8)
    S.setz('sfx', T_['wach'] - .5, K.rueck(.5, .3), .8)
    w = T_['wach']; S.setz('gross', w, X.explosion(2.4), 1); S.setz('gross', w, K.wucht(2.6, 30, 3), 1.1); S.setz('gross', w, X.grollen(2.4, 46), .8); S.setz('chor', w, K.chor([beat.m(x) for x in ('d3', 'g#3', 'd4', 'd#4')], 2.3, 'a', a=.01, r=.1), 1.3); S.setz('str', w, K.streich([beat.m(x) for x in ('d4', 'd#4', 'g#4', 'a4')], 2.3, a=.01, r=.05), 1.1)
    for i, t in enumerate(np.arange(w + .3, T_['aus'] - .05, .3)): S.setz('gross', t, K.taiko(38 + i % 3, .35), .55 + .05 * i)
    e = T_['aus']; S.setz('gross', e, K.wucht(2.2, 32, 2), .8); S.setz('drohn', e, X.leere(2.6, 41.2), .8); S.setz('klick', e + 1.2, X.holz(.12, 420), .5); S.setz('klick', e + 1.4, X.holz(.12, 390), .4)
    return S
def reel():
    R = Reel(3, D, look='kino', glut=.12, vig=1.0, korn=4); f = 'inter-tight-800'
    R.clip(0, T_['gang'], 'h_ein', [(0, 0), (T_['gang'], 79)]); R.clip(T_['gang'], T_['halle'], 'h_gang', [(0, 0), (2.8, 79)]); R.clip(T_['halle'], T_['koen'], 'h_halle', [(0, 0), (2.5, 72)])
    R.clip(T_['koen'], T_['wach'], 'h_koenigin', [(0, 3), (2.4, 38)], z=[(0, 1.35), (2.4, 1.75)], oy=.54); R.clip(T_['wach'], T_['aus'], 'h_koenigin', [(0, 46), (.35, 56), (1.15, 88), (1.3, 93), (2.5, 146)], z=[(0, 1.95, 'expo'), (.5, 1.55), (1.2, 1.25), (2.5, 1.06)], oy=.54)
    R.clip(T_['aus'], D, 'h_koenigin', [(0, 146), (2.7, 158)], z=1.12)
    R.text('there is a cave', 0, T_['gang'], 330, f=f, g=92, sp=-2, art='cut', aus=.1); R.text('under this desert', 0, T_['gang'], 435, f=f, g=92, sp=-2, art='cut', aus=.1)
    R.text('nobody told us', T_['gang'] + .3, T_['halle'], 330, f=f, g=84, sp=-2, art='fade', ein=.25); R.text('what lives in it', T_['gang'] + 1.0, T_['halle'], 430, f=f, g=84, sp=-2, art='fade', ein=.25)
    R.text('that clicking...', T_['halle'] + .5, T_['koen'], 380, f=f, g=84, sp=-2, art='fade', ein=.3); R.text("don't wake her", T_['koen'] + .5, T_['wach'], 380, f=f, g=100, sp=-3, art='fade', ein=.3, aus=0)
    R.text("she's under us", T_['wach'] + .25, T_['wach'] + 1.3, 380, f=f, g=100, sp=-3, art='pop', ein=.15, aus=.05)
    R.ueber(T_['gang'], 'schwarz', .16, .9).ueber(T_['halle'], 'schwarz', .16, .9).ueber(T_['koen'], 'schwarz', .2, 1)
    w = T_['wach']; R.stoss(w, 40, .6).stoss(w + 1.0, 26, .4).stoss(w + 1.8, 26, .4).punch(w, .12).split(w, 26, .35)
    R.danach(lambda im, t: lage(im, 1.01, dx=5 * math.sin(t * 5.2), dy=9 * abs(math.sin(t * 6.04))) if t < T_['koen'] else im)
    R.ende(T_['aus'] + .1, y=930, dunkel=.8, art='fade'); R.cover = 9.6
    R.fuer('t', wort={'there is a cave': 'we found a cave', 'under this desert': 'under the desert'}, ende=dict(frage='would you go in alone?'))
    R.fuer('y', stil=dict(betont=('cave', 'lives', 'clicking', "don't", 'under us'), f='anton-400'), ende=dict(knopf='SUBSCRIBE IF YOU SURVIVED'))
    return R
if __name__ == '__main__': los('s03', reel, stueck)

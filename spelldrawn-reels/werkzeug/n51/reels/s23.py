import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from reel import *
BPM = 160; B = 60 / BPM; NB = 40; f = 'cinzel-900'
def stueck():
    S = G.drill(NB, BPM, 'c', 231, 'hm', (0, 5, 3, 4), 8, 36) if hasattr(G, 'drill') else G.trap(NB, BPM, 'c', 231, 'hm', (0, 5, 3, 4), 8, 36, inst='saite'); [S.setz('gross', b, X.einschlag(1.3, 34), .6) for b in (8, 16, 24)]; return S
def reel():
    R = Reel(23, NB * B, look='kalt', glut=.09, vig=.9)
    kette(R, B, [(0, 4, 'o2_burg', 0, 43), (4, 8, 'w2e_auge', 0, 50), (8, 16, 'w2e_boss', 20, 98, dict(s=34)), (16, 22, 'w2e_kampf', 4, 54, dict(u='whip', s=16)), (22, 28, 'w2e_kampf', 54, 97, dict(s=18)), (28, 34, 'w2e_kampf', 97, 128, dict(s=22)), (34, NB, 'w2e_auge', 20, 59, dict(s=22))])
    R.text('inside this castle', 0, 4 * B, 330, f=f, g=84, art='cut', aus=0); R.text('someone is awake', 4 * B, 8 * B, 330, f=f, g=84, art='fade', ein=.3, aus=0)
    R.text('HRIMGAR', 8 * B, 16 * B, 300, f=f, g=150, art='weit' if 0 else 'pop', ein=.3, aus=.05); R.text('boss of the ice castle', 8.5 * B, 16 * B, 420, f='cinzel-700', g=56, art='fade', ein=.3, aus=.05)
    R.text('bring fire', 16 * B, 22 * B, 330, f=f, g=104, art='pop', ein=.12, aus=.05); R.text('bring friends', 22 * B, 28 * B, 330, f=f, g=104, art='pop', ein=.12, aus=.05)
    R.ende(34.4 * B, y=930, dunkel=.55, f=f, g=112)
    R.fuer('t', wort={'inside this castle': 'do not enter this castle', 'someone is awake': 'you went in'}, ende=dict(frage='who went in first?'))
    R.fuer('y', wort={'inside this castle': 'do not enter this castle', 'someone is awake': 'too late'}, stil=dict(betont=('not', 'too late', 'hrimgar', 'fire', 'friends')), ende=dict(knopf='SUBSCRIBE FOR THE NEXT BOSS'))
    R.cover = 11 * B; return R
if __name__ == '__main__': los('s23', reel, stueck)

import sys; sys.path.insert(0, __file__.rsplit('/', 2)[0])
from reel import *
BPM = 120; B = 60 / BPM; NB = 32; f = 'archivo-black-400'
O = [('d_oase', 'oasis city'), ('d_kolosse', 'the colossi'), ('d_quelle', 'lotus springs'), ('d_tal', 'blooming valley'), ('d_flotte', 'stranded fleet'), ('d_sternwarte', 'observatory'), ('d_schlucht', 'the canyon'), ('d_nomaden', 'nomad camp'), ('d_loewin', 'the lioness')]
def stueck():
    S = G.house(NB, BPM, 'f', 114, 'dor', (0, 3, 4, 3), 2, 28, afro=True); [S.setz('sfx', 2 + i * 2.75, X.wusch(.3, 500, 7000), .5) for i in range(9)]; return S
def reel():
    R = Reel(11, NB * B, look='satt', glut=0, vig=.6)
    kette(R, B, [(0, 2, 'd_auf', 90, 109)] + [(2 + i * 2.75, 4.75 + i * 2.75, n, 0, 43, dict(u=('whip', 'hoch', 'whipl', 'zoom')[i % 4], s=10)) for i, (n, _) in enumerate(O)] + [(26.75, NB, 'd_auf', 60, 109, dict(s=14))])
    R.text('1 level', 0, 2 * B, 380, f=f, g=130, art='cut', aus=0); R.text('9 places', 0, 2 * B, 510, f=f, g=130, art='cut', aus=0)
    for i, (_, t) in enumerate(O): a = 2 + i * 2.75; R.text(str(i + 1), a * B, (a + 2.75) * B, 350, f=f, g=150, art='pop', ein=.15, aus=.04, farb=(255, 220, 130)); R.text(t, a * B, (a + 2.75) * B, 490, f=f, g=92, sp=-1, schatten=.8, art='pop', ein=.15, aus=.04)
    R.ende(27.2 * B, y=930, dunkel=.5, f=f, g=108)
    R.fuer('t', wort={'1 level': '1 level. 9 places.', '9 places': 'where are you moving in?'}, ende=dict(frage='pick a number, 1 to 9'))
    R.fuer('y', stil=dict(betont=('9', 'city', 'colossi', 'lotus', 'valley', 'fleet', 'canyon', 'camp', 'lioness')), ende=dict(knopf='COMMENT YOUR NUMBER'))
    R.cover = 3.5 * B; return R
if __name__ == '__main__': los('s11', reel, stueck)

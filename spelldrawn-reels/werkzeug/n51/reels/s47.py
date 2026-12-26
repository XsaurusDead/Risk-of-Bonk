import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from reel import *
BPM = 152; B = 60 / BPM; NB = 40; f = 'big-shoulders-display-900'
Z = [('kael', 'KAEL'), ('niva', 'NIVA'), ('sylva', 'SYLVA'), ('orin', 'ORIN'), ('vesper', 'VESPER'), ('corvin', 'CORVIN'), ('naia', 'NAIA'), ('tiko', 'TIKO'), ('aldren', 'ALDREN'), ('brann', 'BRANN')]
D = [4] * 6 + [2] * 4; T = [4 + sum(D[:i]) for i in range(11)]
def stueck():
    S = G.phonk(NB, BPM, 'g', 473, 'phr', (0, 0, 1, 0), 4, 36); [S.setz('sfx', T[i] - .5, X.klick(1800), .9) for i in range(10)]; return S
def reel():
    R = Reel(47, NB * B, look='satt', glut=.09, vig=.9)
    k = [(0, 4, 'h_globus', 0, 60)]
    for i, (n, _) in enumerate(Z):
        t, d = T[i], D[i]
        if d == 4: k += [(t, t + 2.5, 'm_' + n, 0, 22, dict(u='whip', z=(1.02, 1.1))), (t + 2.5, t + 4, 'm_' + n, 22, 39, dict(z=(1.25, 1.3), s=20))]
        else: k.append((t, t + 2, 'm_' + n, *{'brann': (19, 39), 'aldren': (19, 39)}.get(n, (4, 30)), dict(u='whip', z=(1.05, 1.18), s=12)))
    k.append((36, NB, 'd_zehn', 0, 60)); kette(R, B, k); R.text('CHOOSE YOUR MAGE', 0, 4 * B, 320, f=f, g=120, sp=2, art='cut', aus=0)
    [R.text(t, T[i] * B, T[i + 1] * B, 300, f=f, g=200, sp=6, art='pop', ein=.1, aus=.03) for i, (_, t) in enumerate(Z)]; [R.text(f'< {i + 1} / 10 >', T[i] * B, T[i + 1] * B, 1330, f='big-shoulders-display-800', g=80, art='cut', aus=.03, farb=(255, 220, 130)) for i in range(10)]
    R.ende(36.4 * B, y=930, dunkel=.55, f=f, g=170); R.fuer('t', wort={'CHOOSE YOUR MAGE': 'who are you playing?'}, ende=dict(frage='drop your main')); R.fuer('y', stil=dict(betont=('mage', 'kael', 'niva', 'sylva', 'orin', 'vesper', 'corvin', 'naia', 'tiko', 'aldren', 'brann')), ende=dict(knopf='COMMENT YOUR MAIN')); R.cover = 5.5 * B; return R
if __name__ == '__main__': los('s47', reel, stueck)

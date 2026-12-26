# reel.py: gemeinsamer Kopf aller Reels. Aufruf: python rXX.py [ton|bogen|film|alles]
import sys, os, time
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_ + '/musik', H_]
from schnitt import *
import beat, klang as X
from beat import Stueck, st, akk, hz, N, SR, T, st2, kante, hall, lufs, lies, schreib, lp, hp, bp, nz, sat, db
OUT = H_ + '/out/'
def rausch(w, h): return
def los(nr, reel, stueck):
    """ton | bogen (drei Boegen) | film (drei Fassungen und Titelbild) | alles; zweites Argument: nur diese Fassungen, z. B. it"""
    m = sys.argv[1] if len(sys.argv) > 1 else 'alles'; F = sys.argv[2] if len(sys.argv) > 2 else 'ity'; t = time.time(); wav = f'{OUT}{nr}.wav'
    if m in ('ton', 'alles', 'beides'): stueck().fertig(wav)
    if m in ('bogen', 'alles', 'beides'):
        r = reel(); z = [i * r.d / 11.999 for i in range(12)]
        for k, pf in enumerate(F): r.bogen(f'{OUT}{nr}_{pf}.jpg', zeiten=[i * r.d / 17.999 for i in range(18)] if pf == 'i' else z, pf=pf)
    if m in ('film', 'alles'):
        r = reel(); r.schreibe({pf: f'{OUT}{nr}_{pf}.mp4' for pf in F}, wav); c = getattr(r, 'cover', .5); [cv2.imwrite(f'{OUT}{nr}_{pf}_cover.jpg', r.bild(c, pf), [1, 93]) for pf in F]
    print(nr, m, F, round(time.time() - t, 1), 's')
import genres as G
def kette(R, B, L, ueb=None):
    """L: [(Schlag von, bis, Szene, Bild von, Bild bis[, Optionen])]; Optionen: e = Verlauf, z = (von, bis), u = Übergang am Anfang, s = Stoß, alles Weitere an clip"""
    for q in L:
        a, b, n, f0, f1 = q[:5]; o = dict(q[5]) if len(q) > 5 else {}; e = o.pop('e', None); z = o.pop('z', None); u = o.pop('u', None); s_ = o.pop('s', None)
        R.clip(a * B, b * B, n, [(0, f0, e) if e else (0, f0), ((b - a) * B, f1)], z=[(0, z[0]), ((b - a) * B, z[1])] if z else 1., **o)
        if u and a: R.ueber(a * B, u, .13, .8)
        if s_: R.stoss(a * B, s_, .28).punch(a * B, .05)
    return R

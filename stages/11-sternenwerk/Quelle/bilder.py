"""Vorlagen für die Bilder des Startmenüs (Rahmen, Knöpfe, Kronen, Emblem): volle Fassung, nicht im Spiel. Danach zeichnet bilder.cjs sie mit dem Shader des Spiels.
python3 bilder.py -> $BAU/bilder/sternenwerk.glb"""
import bauen, tafel
from bauen import *


def stk(name, *a, **k): return Stueck(name, name, 1.0, .03, *a, **k)
def b_rahmen():
    s = stk('BRahmen', w=tafel.W, h=tafel.H, br=tafel.BR); a, e = tafel.leisten(tafel.W, tafel.H, 1); s.dazu(a, art=GOLD, w=.55, starr=True); s.dazu(e, art=EMAIL, p=e.U[:, 0], w=.5, starr=True)
    for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))): tafel.ecke(s, i, sx, sy)
    return s
def b_krone(): s = stk('BKrone', w=tafel.W, h=tafel.H); tafel.krone(s); return s
def b_fuss(): s = stk('BFuss', w=tafel.W, h=tafel.H); tafel.fuss(s); return s
def b_emblem():
    """Astrolabium: Teilkreis, zwei Reifen auf Achsen, Kristallstern. Eine Schleife dauert 4 s."""
    s = stk('BEmblem', w=1, h=1); T_ = 4.0; b = ringrohr(.440, .020, G1, 96, 12, .7) + ringrohr(.476, .009, G3, 96, 8, .8) + ringrohr(.404, .008, G3, 96, 8, .8) + teilung(.440, 72, .030, .016, .0022, .021)
    s.dazu(b, art=GOLD); s.dazu(ringrohr(.422, .006, BLAU, 96, 6, .9), art=EMAIL)
    for i in range(8):
        w = i * 45; k = blatt(.085 if i % 2 else .12, .030 if i % 2 else .038, zack=4, dick=.008) + kugel(.011, (0, .107 if i % 2 == 0 else .077, .024), G3, 12, 8); s.dazu(k.t(0, .470, -.004).r(0, 0, w), art=GOLD, w=.9)
        if i % 2 == 0: g = schliff(.030, (EIS, '#ffcf6a')[i // 2 % 2], 10, .026); s.dazu(g.t(0, .440, .022).r(0, 0, w), art=KRISTALL, p=i / 8, w=2); s.dazu(ringrohr(.031, .0055, G3, 24, 7, .8).t(0, .440, .024).r(0, 0, w), art=GOLD)
    for n, r, op, kipp in (('R1', .355, ('d', 0, np.pi / T_), 0), ('R2', .300, ('d', 1, np.pi / T_), 0)):
        t = s.teil(n, (0, 0, 0), [op]); q = ringrohr(r, .012, G3, 80, 9, .8) + ringrohr(r - .020, .0065, G1, 80, 7, .7) + teilung(r - .010, 48, .016, .010, .0018, .004) + teilung(r - .010, 48, .016, .010, .0018, .004).r(0, 180, 0)
        for v in (1, -1): q += kugel(.022, ((r + .012) * v if n == 'R1' else 0, 0 if n == 'R1' else (r + .012) * v, 0), G1, 14, 10)
        s.dazu(q, t, GOLD, w=1.0)
    t = s.teil('Stern', (0, 0, 0), [('d', 1, np.pi / T_ * 2)]); st = platte(stern2d(4, .070, .225), .001, 0, c=EIS, g=1, unten=False, woelb=.075); s.dazu(st + platte(stern2d(4, .070, .225), .001, 0, c=EIS, g=1, unten=False, woelb=.075).r(0, 180, 0), t, KRISTALL, p=.4, w=2)
    t = s.teil('Kranz', (0, 0, 0), [('d', 1, np.pi / T_ * 2)]); s.dazu(platte(stern2d(4, .055, .150), .001, 0, c=G3, g=.9, unten=False, woelb=.055).r(0, 0, 45) + platte(stern2d(4, .055, .150), .001, 0, c=G3, g=.9, unten=False, woelb=.055).r(0, 0, 45).r(0, 180, 0), t, GOLD, w=1.0); return s


if __name__ == '__main__':
    setze('voll'); kern.R = np.random.default_rng(7); g = Glb(); g.j['asset']['generator'] = 'Sternenwerk'; g.j['materials'] = [dict(name='SW')]; g.j['extensionsUsed'] = g.j['extensionsRequired'] = ['KHR_mesh_quantization']
    for f in (b_rahmen, b_krone, b_fuss, b_emblem): s = f().fertig(); x = s.fassung(None, 0, 'voll'); print(s.name, len(x['F'])); netz(g, s, x)
    os.makedirs(BAU + '/bilder', exist_ok=True); g.schreib(BAU + '/bilder/sternenwerk.glb')

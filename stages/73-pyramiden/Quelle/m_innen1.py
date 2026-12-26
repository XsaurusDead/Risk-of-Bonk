"""Innenteile der neuen Pyramiden, Teil 1: Stufen (König und blaue Fayence), Knick (Sternwarte), Ziegel (Löwin).
Säulen 5,75 m, Wandbilder mit der Rückseite bei z = 0 und Unterkante bei y = 0, Hängeteile mit dem Haken im Ursprung (hängen nach −y)."""
from kern import *
from kern import _figur, _netz
from m_aussen import djed, stern_voll, zinne, glasdorn, leiterbahn, busch
from m_hallen import loewenbild
import wueste as _w
BLAU, HBLAU, FAY = '#1c6f9c', '#38a8c8', '#2796b4'
def I(p): return f'Innenteile {p}'
def zc(n, h, d=.03, c=GOLD, st='metall', g=1., f=None):
    z = zeichen(n, h, d, c, st, g, *(() if f is None else (f,))); lo, hi = z.box(); return z.t(-(lo[0] + hi[0]) / 2, 0, 0)
def gd(P, c=GOLD, n=(32, 14, 8), st=None, g=None, **k): s, gg = lack(c); k.setdefault('laengs', False); n = (n[0], int(n[1] * (1.5 if max(abs(q[0]) for q in P) > .25 else 1.15)), n[2] + (1 if max(abs(q[0]) for q in P) > .25 else 0)); return dreh(P, seg(*n), st or s, c, gg if g is None else g, **k)
def reif(r, y, b=.05, d=.04, c=GOLD, n=(40, 16, 9)): return gd([(r, y - b / 2), (r + d, y - b * .2), (r + d, y + b * .2), (r, y + b / 2)] if S.art != 'q' else [(r, y - b / 2), (r + d, y), (r, y + b / 2)], c, n)
def podest(w, h, d, seed, c=HELLS, band='gold', kopf=OCKER):
    """Rechteckiger Sockel mit Schriftband, Mitte über dem Ursprung."""
    m = block(w, h, d, seed, c, .02, 3, ohne='-y').t(0, h / 2, 0) + block(w + .10, min(.10, h * .25), d + .10, seed + 1, kopf, .02, 0, ohne='-y').t(0, h - .02, 0) + (block(w + .12, .10, d + .12, seed + 2, kopf, .02, 0, ohne='-y').t(0, .05, 0) if nah() else M()); b = min(.26, h * .42)
    return m + (sum((fries(q - .06, b, band).t(0, h * .5, z / 2 + .006).r(0, k * 90, 0) for k, (q, z) in enumerate(((w, d), (d, w), (w, d), (d, w)))), M()) if nah() and band else M())
def rahmen(b, h, t=.14, d=.16, c=GOLD2, seed=1):
    return sum((block(q, t, d, seed + i, c, .02, 0, *(('metall',) if c in (GOLD, GOLD2) else ()), g=1. if c in (GOLD, GOLD2) else 0.).t(0, y, d / 2) for i, (q, y) in enumerate(((b + 2 * t, -t / 2), (b + 2 * t, h + t / 2)))), M()).t(0, t, 0) + sum((block(t, h, d, seed + 3, c, .02, 0, *(('metall',) if c in (GOLD, GOLD2) else ()), g=1. if c in (GOLD, GOLD2) else 0.).t(s * (b + t) / 2, h / 2 + t, d / 2) for s in (-1, 1)), M())
def bildgrund(b, h, c, st='stein', g=0.): return feld4((-b / 2, 0, 0), (b / 2, 0, 0), (b / 2, h, 0), (-b / 2, h, 0), st, c, je(voll=.4, pc=1, q=1.6), je(voll=6, pc=2, q=1), g)
def kettenzug(l, n=None, c=GOLD2, r=.02):
    """Kette von (0,0,0) nach unten."""
    n = n or int(l / .16)
    if S.art not in ('voll', 'pc'): return rohr([(0, 0, 0), (0, -l, 0)], r * .8, 3, 'metall', c, 1.)
    return sum((rohr([(np.cos(w) * .032, np.sin(w) * .062, 0) for w in np.linspace(0, TAU, je(voll=11, pc=7) + 1)[:-1]], r * .5, seg(6, 3, 3), 'metall', c, 1., geschlossen=True).r(0, 90 * (i % 2), 0).t(0, -(i + .5) * l / n, 0) for i in range(n)), M())
def haken(): return gd([(0, .02), (.16, .02), (.18, -.02), (.12, -.07), (.04, -.09), (0, -.09)][::-1], GOLD, (22, 10, 6))
def ringrohr(r, d, c=GOLD, n=(64, 30, 16), y=0., k=(8, 5, 3), mat=None):
    s, g = lack(c); m = rohr([(np.cos(t) * r, y, np.sin(t) * r) for t in np.linspace(0, TAU, je(voll=n[0], pc=n[1], q=n[2], pcf=10, qf=8) + 1)[:-1]], d, seg(*k), s if mat is None else 'weiss', c, g if mat is None else 0., geschlossen=True); return m if mat is None else m.stoff(mat)
def licht_(r, c, mat='licht', n=(18, 10, 6)): return kugel(r, seg(*n), 'weiss', c).stoff(mat)


# ================================================================ Stufen: König und blaue Fayence
P = 'Stufen'
@modell('PyrStufen_Saeule', 'Djed-Säule mit Fayenceringen', I(P), stufen=2, ao=.35, note='Gebündelter Schaft, blaue Kachelringe, vierfaches Djed-Kapitell; 5,75 m')
def st_saeule(a):
    rf = (lambda th, y: 1 + .045 * np.abs(np.sin(th * 6)) * (.62 < y < 4.55 if np.isscalar(y) else ((y > .62) & (y < 4.55)))) if S.art in ('voll', 'pc') else None
    a += gd([(0, 0), (.82, 0), (.84, .10), (.80, .26), (.66, .34), (.58, .44)], HELLS, (52, 20, 9), st='stein', g=0.) + dreh([(.56, .42), (.50, .9), (.47, 2.6), (.44, 4.6), (.44, 5.42)], seg(96, 36, 10), 'stein', '#f0dcb4', mod=rf, laengs=True)
    for y, h, c in ((.98, .42, FAY), (2.35, .62, BLAU), (3.9, .42, FAY)):
        n = int(je(voll=20, pc=14, q=9)); a += gd([(.505, y - h / 2), (.54, y - h / 2 + .03), (.54, y + h / 2 - .03), (.505, y + h / 2)], c, (48, 18, 9), st='email', g=.35) + friesring(.546, y, h * .55, 'gold' if c == BLAU else 'borte', n) + reif(.52, y - h / 2, .06, .05) + reif(.51, y + h / 2, .06, .05)
    for i in range(4): y = 4.52 + i * .20; r = .84 - .03 * i; a += gd([(.44, y - .02), (r, y + .015), (r + .02, y + .05), (r, y + .10), (.44, y + .14)], [FAY, GOLD, BLAU, GOLD][i], (52, 20, 9))
    a += block(1.22, .38, 1.22, 3801, HELLS, .03, 2).t(0, 5.56, 0) + (sum((fries(1.16, .22, 'gold').t(0, 5.56, .615).r(0, k * 90, 0) for k in range(4)), M()) if nah() else M()); a.teil(edelstein(.11, '#6fe0ff', mat='aqua').t(0, 2.35, .56), (0, 2.35, .56), pulst(.16, 3))
@modell('PyrStufen_Wandbild', 'Wandbild: Lauf des Königs', I(P), stufen=2, ao=.25, note='Kachelgrund, laufender König zwischen Grenzsteinen, Flügelsonne; 3,3 × 2,6 m')
def st_wandbild(a):
    b, h = 3.0, 2.3; a += rahmen(b, h, .15, .16, HELLS, 3810); a += kacheln(b, h, 12, 9, [BLAU, FAY, '#2c6fc0', '#1f8fa8'], 3812, z=.05).t(0, .15, 0) if nah() else bildgrund(b, h, FAY, 'email', .3).t(0, .15, .05)
    if not nah(): return
    q = _figur('mensch', 1.55, .06, None, stab=False, rock=CREME_); a += q.t(0, .36, .08); fe, so, fl, fr = fluegelsonne(2.2, .42, .05); a += (fe + fl + fr + so).t(0, 2.12, .08)
    for s in (-1, 1): a += sum((lochplatte(np.array([(-.13, 0), (.13, 0)] + [(np.cos(w) * .13, .16 + np.sin(w) * .14) for w in np.linspace(0, np.pi, 6)]), [], .03, 'metall', GOLD, g=1.).t(s * 1.1, .36 + i * .38, .07) for i in range(3)), M()) + zc('ankh', .42, .03, KARNEOL, 'email', .3).t(s * .72, 1.45, .07) + zc(('falke', 'sonne')[s > 0], .34, .03).t(s * 1.18, 1.62, .07)
    a += fries(b, .18, 'gold').t(0, .25, .09)
@modell('PyrStufen_Sockel', 'Schausockel aus Fayence', I(P), stufen=2, ao=.35, note='Blauer Rundsockel mit Goldreifen; 1 m hoch, Platte 0,8 m')
def st_sockel(a):
    a += gd([(0, 0), (.56, 0), (.58, .08), (.50, .14), (.42, .20)], HELLS, (44, 18, 9), st='stein', g=0.) + gd([(.42, .19), (.38, .50), (.42, .80)], FAY, (44, 18, 9)) + gd([(.42, .80), (.50, .86), (.52, .94), (.48, 1.0), (0, 1.0)], HELLS, (44, 18, 9), st='stein', g=0.) + friesring(.392, .50, .28, 'borte', int(je(voll=22, pc=16, q=9))) + reif(.41, .24) + reif(.40, .74)
@modell('PyrStufen_Haenge', 'Lotuskrone', I(P), stufen=2, ao=.25, note='Hängeleuchter: umgekehrter blauer Lotus mit sechs Lichtschalen, schwingt leicht; 2,4 m lang')
def st_haenge(a):
    a += haken(); m = kettenzug(1.15).t(0, -.08, 0) + gd([(0, -1.2), (.10, -1.22), (.16, -1.34), (.08, -1.44), (.12, -1.52)][::-1], GOLD)
    for l, (n, r, c) in enumerate(((8, .95, BLAU), (8, .66, HBLAU))): m = m + sum((platte(np.array([(-.10, 0), (.10, 0), (.17, .45), (0, 1.0), (-.17, .45)]) * r, .03, .008, 'email', c, .35).r(-118 - l * 14, 0, 0).t(0, -1.42 - l * .04, .06).r(0, i * 360 / n + l * 22.5, 0) for i in range(n)), M()) if S.art != 'q' or l == 0 else m
    m = m + ringrohr(.86, .03, y=-1.72)
    for i in range(6): w = i * TAU / 6; p = A(np.cos(w) * .86, -1.76, np.sin(w) * .86); m = m + gd([(0, -.10), (.09, -.07), (.13, .02), (.10, .02), (0, -.04)], GOLD, (18, 9, 6)).t(*p) + licht_(.075, '#fff0c0', n=(12, 8, 5)).t(*(p + A(0, .05, 0)))
    m = m + licht_(.19, '#bfeaff', 'aqua').t(0, -1.88, 0) + gd([(0, -2.34), (.05, -2.26), (.03, -2.14), (.10, -2.04), (.17, -1.97)], GOLD); a.teil(m, (0, 0, 0), pendelt(2.2, 2, (0, 0, 1)))
@modell('PyrStufen_Koenig', 'Sitzbild des Königs', I(P), stufen=2, ao=.4, note='Thronender König mit Goldschurz, Hände auf den Knien, Kobra glimmt; 3,1 m hoch')
def st_koenig(a):
    a += podest(1.5, .42, 2.0, 3830, HELLS); a += block(1.05, .86, 1.0, 3834, '#4a78a8', .02, 2).t(0, .84, -.36) + block(1.05, 1.0, .22, 3835, '#4a78a8', .02, 2).t(0, 1.7, -.78) + (sum((fries(.92, .30, 'gold').r(0, s * 90, 0).t(s * .53, .86, -.36) for s in (-1, 1)), M()) if nah() else M()); H = '#e0a868'; g = gruppe(.04)
    for s in (-1, 1): g.kette('k', [(s * .20, .50, .52, .10), (s * .20, .85, .46, .125), (s * .20, 1.28, .40, .13)], H, k=.05); g.kette('k', [(s * .20, 1.32, .38, .155), (s * .20, 1.36, -.25, .19)], CREME_, k=.05); g.ei('k', (s * .20, .48, .66), (.10, .06, .20), H, k=.03); g.kette('k', [(s * .42, 2.16, -.30, .12), (s * .46, 1.75, -.22, .10), (s * .26, 1.53, .16, .075), (s * .21, 1.52, .34, .07)], H, k=.04)
    g.kette('k', [(0, 1.42, -.34, .28), (0, 1.80, -.36, .25), (0, 2.10, -.36, .29)], H, k=.08, sx=1.15); g.kette('k', [(0, 2.25, -.35, .12), (0, 2.42, -.33, .11)], H, k=.05); a += bildwerk(g, (-.75, .40, -.80), (.75, 2.6, .95), .02, (30000, 2400, 620, 200, 100), skal=.5, patina=.08)
    a += GRAB.pharao_(.74, tri=(14000, 1100, 300, 90, 50)).t(0, 2.18, -.33) + (halskragen(.14, .42, .22).t(0, 2.28, -.33) if nah() else M()) + (gd([(.27, 0), (.30, .03), (.30, .11), (.27, .14)], GOLD, (36, 16, 8)).s_(1.15, 1, 1).t(0, 1.46, -.34) + block(.26, .02, .62, 3838, GOLD, .004, 0, 'metall', g=1.).t(0, 1.55, .08) + block(.26, .52, .02, 3839, LAPIS, .004, 0, 'email', g=.3).t(0, 1.28, .56) if nah() else M()); STA.augen(a, .10, 2.18 + .62 * .74, .0, .022, ph=.2)
@modell('PyrStufen_Djed', 'Großer Djed-Pfeiler', I(P), stufen=2, ao=.35, note='Goldener Pfeiler des Osiris mit Kristall, Wimpel wehen; 2,9 m hoch')
def st_djed(a):
    a += podest(1.1, .40, 1.1, 3840, HELLS); a += djed(2.2, .27, GOLD).t(0, .40, 0); a += sum((reif(.235, .40 + y, .10, .03, c) for y, c in ((.75, BLAU), (.92, KARNEOL), (1.09, FAY))), M()); a.teil((edelstein(.13, '#6fe0ff', mat='aqua') + edelstein(.13, '#6fe0ff', mat='aqua').r(0, 180, 0)).t(0, 2.86, 0), (0, 2.86, 0), Motion('starr', spin=1, bob=.05, bob_c=3))
    for s in (-1, 1): m = LAG.fahnennetz(.22, .95, KARNEOL if s < 0 else BLAU, 3843 + s, 'ankh'); lo, hi = m.box(); a.tuch(m.t(-(lo[0] + hi[0]) / 2, 2.30 - hi[1], 0).r(0, s * 38, 0).t(s * .30, 0, .20), .04, 3, (0, 0, 1), 2.30)
@modell('PyrStufen_Nilpferd', 'Blaues Fayence-Nilpferd', I(P), stufen=2, ao=.4, note='Glasiertes Nilpferd mit aufgemalten Lotusblüten, Ohren zucken; 2,1 m lang')
def st_nilpferd(a):
    B = FAY; a += podest(1.25, .45, 2.15, 3850, HELLS); g = gruppe(.10); y = .45
    g.ei('k', (0, y + .66, -.16), (.46, .43, .80), B, k=.12); g.ei('k', (0, y + .72, .62), (.32, .31, .36), B, k=.12); g.ei('k', (0, y + .60, .88), (.335, .22, .20), B, k=.08); g.ei('k', (0, y + .46, .84), (.27, .10, .20), B, k=.04)
    for sx in (-1, 1):
        for z in (-.66, .36): g.kette('k', [(sx * .27, y + .40, z, .17), (sx * .28, y + .08, z, .145)], B, k=.08)
        g.ei('k', (sx * .15, y + .77, 1.0), (.05, .04, .05), B, k=.03); g.ei('k', (sx * .19, y + .92, .70), (.065, .06, .07), B, k=.03)
    g.kette('k', [(0, y + .70, -.94, .06), (0, y + .52, -1.02, .035)], B, k=.05); a += bildwerk(g, (-.62, y - .02, -1.12), (.62, y + 1.25, 1.16), .02, (30000, 2000, 560, 180, 90), stoff='email', skal=1.0, patina=0, email=(B,))
    if nah():
        D = '#16264a'
        def drauf(m, s): return m.biege(lambda Q: np.c_[s * (.468 * np.sqrt(np.clip(1 - ((Q[:, 1] - y - .66) / .44) ** 2 - ((Q[:, 2] + .16) / .82) ** 2, .05, 1)) + .012 + np.abs(Q[:, 0])), Q[:, 1:]])
        for s in (-1, 1): a += sum((drauf(zeichen(n, h, .008, D, 'email', .4, f=0).r(0, s * 90, 0).t(0, y + yy, z), s) for n, h, yy, z in (('papyrus', .34, .52, -.42), ('schilf2', .30, .56, .02), ('feder', .26, .60, .28))), M()) + kugel(.035, seg(12, 7, 5), 'email', D, .5).t(s * .245, y + .93, .735); a.teil(kugel(.075, seg(12, 7, 5), 'email', B, .4).s_(.8, 1, .45).t(s * .20, y + .965, .50), (s * .19, y + .93, .50), pendelt(14, 4, (0, 0, 1), ph=.3 * (s > 0)))
        a += MP.rosette(.17, D).r(-80, 0, 0).t(0, y + 1.10, -.10)
@modell('PyrStufen_Gefaesse', 'Leuchtende Alabastergefäße', I(P), stufen=2, ao=.35, note='Fünf Steingefäße auf einer Bank, warmes Licht atmet in den Öffnungen; 1,9 m breit')
def st_gefaesse(a):
    a += podest(1.9, .50, .8, 3860, '#e8d0a0'); AL = ['#f8ecd4', '#f2dcb4', '#e8c898']; F_ = [([(0, 0), (.13, 0), (.10, .05), (.20, .22), (.24, .42), (.17, .60), (.10, .66), (.15, .72)], -.66), ([(0, 0), (.16, 0), (.17, .10), (.13, .50), (.12, .78), (.17, .86)], -.22), ([(0, 0), (.09, 0), (.08, .08), (.22, .20), (.26, .34), (.24, .40)], .22), ([(0, 0), (.12, 0), (.22, .16), (.20, .34), (.09, .52), (.09, .80), (.16, .90)], .64)]
    for i, (p, x) in enumerate(F_):
        z = .10 * (-1) ** i; a += dreh(spline(p, je(voll=5, pc=2, q=1)), seg(40, 18, 9), 'stein', AL[i % 3], .15, laengs=False).t(x, .5, z) + reif(p[-1][0] - .01, .5 + p[-1][1], .03, .02).t(x, 0, z) + (friesring(p[-3][0] + .012, .5 + p[-3][1] * .8, .08, 'borte', 14).t(x, 0, z) if S.art in ('voll', 'pc') and i in (1,) else M()); a.teil(scheibe_(p[-1][0] - .01, .5 + p[-1][1] - .03, 'weiss', '#ffcf80', 0., n=(20, 12, 8), mat='sonne').t(x, 0, z), (x, .5 + p[-1][1] - .03, z), pulst(.05, 2, ph=i * .27))
    SCH.funkeln(a, (0, 1.35, 0), .75, .5, je(voll=4, pc=3, q=2), '#ffe0a0', 3)
def bootsrumpf(l, b, h, c, st='eiche', auf=.8, innen=.62):
    """Bootsrumpf längs x mit hochgezogenen Enden, Kiel bei y = 0; außen und innen geschlossen."""
    nt, nu = je(voll=34, pc=17, q=10, pcf=7, qf=6), je(voll=13, pc=8, q=5, pcf=4, qf=4); t = np.linspace(-1, 1, nt); u = np.linspace(-np.pi / 2, np.pi / 2, nu); R = lambda k: np.array([[(x * l / 2, auf * abs(x) ** 3.2 + h * (1 - np.cos(q) * (1 - .55 * abs(x) ** 2) * k), np.sin(q) * (b / 2) * k * max(.03, (1 - abs(x) ** 2.4)) ** .62) for q in u] for x in t]); o = _netz(R(1.0), st, c, 0., None, .6); s = np.sign((o.N * (o.P - A(0, h * 1.2, 0) * [0, 1, 0])).sum()); i_ = _netz(R(.90), st, c, 0., None, .6)
    fix = lambda m, aus: (lambda fn, z: M(m.P, m.N * 1., m.U, m.C, m.G, m.F, m.K))(0, 0)
    def richte(m, aus):
        fn = np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]]); mi = m.P[m.F].mean(1); d = (fn * (mi - np.c_[mi[:, 0], np.full(len(mi), h * 1.05) + auf * np.abs(mi[:, 0] / (l / 2)) ** 3.2, 0 * mi[:, 0]])).sum(1) * aus; m.F[d < 0] = m.F[d < 0][:, ::-1]; e = (m.N * (m.P - np.c_[m.P[:, 0], h * 1.05 + auf * np.abs(m.P[:, 0] / (l / 2)) ** 3.2, 0 * m.P[:, 0]])).sum(1) * aus < 0; m.N[e] *= -1; return m
    i_.C = i_.C * innen; return richte(o, 1) + richte(i_, -1) + sum((rohr([(x * l / 2, auf * abs(x) ** 3.2 + h, s * (b / 2) * .97 * max(.03, (1 - abs(x) ** 2.4)) ** .62) for x in t], .022 * l / 3, seg(7, 4, 3), 'metall', GOLD, 1.) for s in (-1, 1)), M())
@modell('PyrStufen_Barke', 'Barke des Königs', I(P), stufen=2, ao=.35, note='Zedernbarke mit Goldlotus an Bug und Heck, Baldachin und Rudern, schaukelt auf ihrem Gestell; 3,6 m lang')
def st_barke(a):
    a += sum((podest(.32, .55, .95, 3870 + i, HELLS, 'borte').t(x, 0, 0) for i, x in enumerate((-.8, .8))), M()); m = bootsrumpf(3.3, .85, .42, '#b87840').t(0, .52, 0)
    for s in (-1, 1):
        m = m + gd(spline([(.03, 0), (.05, .12), (.14, .30), (.10, .34), (0, .30)], 2), GOLD, (18, 9, 6)).r(0, 0, -s * 38).t(s * 1.62, 1.66, 0) + (sum((rohr([(s * .2 + k * .28 - .4, 1.0, s * .30), (s * .2 + k * .28 - .55, .42, s * .72)], .014, 4, 'eiche', '#d8a060') + lochplatte(np.array([(-.05, 0), (.05, 0), (.04, -.24), (-.04, -.24)]), [], .015, 'metall', GOLD, g=1.).r(38 * s, 0, 0).t(s * .2 + k * .28 - .55, .44, s * .70) for k in range(3)), M()) if S.art in ('voll', 'pc') else M()) + sum((rohr([(s * .42, .98, z), (s * .42, 1.72, z)], .022, seg(8, 5, 3), 'metall', GOLD, 1.) for z in (-.24, .24)), M())
        if nah(): m = m + zc('auge', .20, .012, LAPIS, 'email', .3, f=0).r(0, 0 if s > 0 else 180, 0).t(1.05 * s, .92, s * .335)
    m = m + block(1.10, .07, .68, 3875, LAPIS, .015, 0, 'email', g=.3).t(0, 1.75, 0) + (fries(1.06, .13, 'gold').t(0, 1.66, .335) + fries(1.06, .13, 'gold').r(0, 180, 0).t(0, 1.66, -.335) + block(.5, .16, .34, 3877, KARNEOL, .03, 0, 'samt').t(0, 1.06, 0) if nah() else M()) + block(1.3, .04, .60, 3876, '#d8a060', .01, 3, 'eiche').t(0, .94, 0); a.teil(m, (0, .55, 0), Motion('starr', osc=2.0, osc_c=2, axis=(0, 0, 1), bob=.015, bob_c=3))
    if nah(): a.teil(licht_(.07, '#ffe0a0', 'sonne').t(0, 1.42, 0), (0, 1.42, 0), pulst(.14, 3))


# ================================================================ Knick: Sternwarte
P = 'Knick'; NB = '#2c3f94'
@modell('PyrKnick_Saeule', 'Sternensäule', I(P), stufen=2, ao=.35, note='Weiße Palmsäule mit nachtblauem Sternenband, das um den Schaft läuft; 5,75 m')
def kn_saeule(a):
    a += saeule(5.75, .52, 3900, 'palme', c='#fbf4e4', bund=(LAPIS, GOLD, '#ffffff', GOLD, LAPIS)); a += gd([(.535, 1.9), (.56, 1.94), (.55, 3.0), (.525, 3.04)], NB, (48, 18, 9), st='email', g=.35) + reif(.54, 1.9, .07, .05) + reif(.53, 3.04, .07, .05); n = je(voll=9, pc=7, q=5); m = sum((stern_voll(.10 if i % 2 else .15).t(0, 2.47 + .22 * np.sin(i * 2.2), .60).r(0, i * 360 / n, 0) for i in range(n)), M()); a.teil(m.stoff('licht'), (0, 2.47, 0), dreht(1))
@modell('PyrKnick_Wandbild', 'Wandbild: Himmelsgöttin Nut', I(P), stufen=2, ao=.25, note='Nut wölbt sich über die Sonnenbarke, Sterne auf Nachtblau; 3,3 × 2,6 m')
def kn_wandbild(a):
    b, h = 3.0, 2.3; a += rahmen(b, h, .15, .16, '#fbf4e4', 3910) + bildgrund(b, h, '#22358a', 'email', .3).t(0, .15, .05)
    if not nah(): return
    H = '#e0a868'; k = lambda P, r, c=H, st='stein': rohr(spline(P, je(voll=5, pc=3, q=1)), r, seg(12, 7, 4), st, c); a += k([(-1.08, .34, .09), (-1.20, .42, .09), (-1.22, .95, .09), (-1.16, 1.55, .09), (-1.02, 1.88, .09)], lambda t: .055 + .055 * t) + k([(-1.10, 1.70, .10), (-.92, 1.98, .10), (-.45, 2.10, .10), (.20, 2.10, .10), (.62, 2.02, .10)], lambda t: .135 - .03 * np.sin(np.pi * t) , LAPIS, 'samt') + k([(.55, 2.03, .10), (.90, 1.90, .10), (1.10, 1.45, .10), (1.18, .90, .10), (1.20, .36, .10), (1.08, .32, .10)], lambda t: .085 - .045 * t); a += kugel(.115, seg(16, 10, 6), 'stein', H).s_(.95, 1.1, .7).t(.60, 1.76, .14) + k([(.62, 1.93, .15), (.44, 1.86, .15), (.40, 1.62, .14), (.44, 1.42, .13)], lambda t: .085 - .02 * t, '#1c1c34', 'samt') + (kugel(.018, 6, 'email', '#14162c', .4).t(.665, 1.76, .215) + rohr([(.50, 1.88, .20), (.69, 1.86, .20)], .018, 5, 'metall', GOLD, 1.) if S.art != 'q' else M()) + sum((rohr([(x - .015, y - .10, .10), (x + .01, y + .10, .10)], .145, seg(12, 7, 4), 'metall', GOLD, 1.) for x, y in ()), M())
    g = rng(3912); a += sum((stern_voll(g.uniform(.05, .10)).t(x, y, .10) for x, y in ((-.8, 1.45), (-.45, 1.75), (.0, 1.62), (.35, 1.82), (.65, 1.45), (-.2, 1.25), (.5, 1.05), (-.75, .95))), M()).stoff('stern')
    a += sum((lochplatte(np.array(stern2d(5, .05, .021)), [], 0, 'weiss', '#fff0c0').t(-.95 + .22 * i, 2.12 + .02 * np.sin(i), .20) for i in range(8)), M()).stoff('stern'); bo = lochplatte(np.array([(-.62, .22), (-.46, .0), (.46, .0), (.62, .22), (.40, .10), (-.40, .10)]), [], .04, 'metall', GOLD, g=1.); a.teil((bo + zc('skarab', .34, .03, TUERKIS, 'email', .3).t(0, .10, 0)).t(0, .62, .08), (0, .7, .1), Motion('starr', bob=.02, bob_c=3)); a.teil(licht_(.12, '#ffd070', 'sonne').s_(1, 1, .4).t(0, 1.12, .10), (0, 1.12, .1), pulst(.08, 2)); a += fries(b, .20, 'gold').t(0, .27, .08)
@modell('PyrKnick_Sockel', 'Schausockel mit Mondphasen', I(P), stufen=2, ao=.35, note='Achteckiger weißer Sockel mit Goldmonden; 1 m hoch, Platte 0,8 m')
def kn_sockel(a):
    k = 8 / max(S.q, 1e-6); a += dreh([(0, 0), (.58, 0), (.58, .10), (.46, .16), (.40, .24), (.36, .74), (.44, .84), (.50, .88), (.50, 1.0), (0, 1.0)], k, 'stein', '#fbf4e4', hart=20, laengs=False).r(0, 22.5, 0) + sum((dreh([(r, y - .02), (r + .02, y), (r, y + .02)], k, 'metall', GOLD, 1., hart=20, laengs=False).r(0, 22.5, 0) for r, y in ((.42, .23), (.37, .74))), M())
    if nah(): a += sum(((platte(mond2d(.10, .18 + .5 * (i % 4) / 4, je(voll=14, pc=8, q=5)), .02, .004, 'metall', GOLD, 1.) if i % 4 else gd([(0, .02), (.09, .01), (.10, 0)][::-1], GOLD).r(90, 0, 0)).t(0, .48, .355).r(0, i * 45, 0) for i in range(8)), M())
@modell('PyrKnick_Haenge', 'Planetenwerk', I(P), stufen=2, ao=.2, note='Goldenes Planetenwerk unter der Decke: sieben Wandelsterne kreisen um eine Sonne; 2,2 m lang, 2,6 m breit')
def kn_haenge(a):
    a += haken() + kettenzug(.9).t(0, -.08, 0) + gd([(0, -1.05), (.10, -1.06), (.12, -1.0), (.05, -.95)], GOLD) + rohr([(0, -1.0, 0), (0, -1.5, 0)], .03, seg(8, 5, 3), 'metall', GOLD, 1.); a.teil(licht_(.24, '#ffd070', 'sonne').t(0, -1.62, 0), (0, -1.62, 0), pulst(.05, 3))
    for i, (r, y, k, c, z) in enumerate(((.52, -1.35, .07, '#c8a078', 3), (.80, -1.55, .10, '#ffb070', 2), (1.05, -1.75, .09, '#6fa8ff', -2), (1.28, -1.45, .13, '#e0b080', 1)) if S.art != 'q' else ((.62, -1.4, .09, '#ffb070', 2), (1.0, -1.7, .11, '#6fa8ff', -1))):
        w = i * 1.7; m = ringrohr(r, .012, y=0) + sum((kugel(k * (1 if j == 0 else .6), seg(18, 10, 6), 'email', c if j == 0 else GOLD2, .3).t(np.cos(w + j * 2.6) * r, 0, np.sin(w + j * 2.6) * r) for j in range(2)), M()) + (ringrohr(k * 1.9, .010, GOLD, (24, 14, 8)).r(24, 0, 0).t(np.cos(w) * r, 0, np.sin(w) * r) if i == 3 else M()); a.teil(m.t(0, y, 0), (0, y, 0), Motion('starr', spin=z, axis=(.10 * (-1) ** i, 1, .08)))
@modell('PyrKnick_Armillar', 'Große Armillarsphäre', I(P), stufen=2, ao=.25, note='Drei Goldringe drehen gegeneinander um eine leuchtende Erde; 2,9 m hoch')
def kn_armillar(a):
    a += podest(1.1, .5, 1.1, 3930, '#fbf4e4'); a += gd(spline([(0, .5), (.30, .5), (.24, .60), (.10, .72), (.13, .84), (.05, .94)], je(voll=4, pc=2, q=1)), GOLD, (30, 14, 8)); y = 1.90
    a += sum((rohr(spline([(np.cos(w) * .06, .92, np.sin(w) * .06), (np.cos(w) * .75, 1.05, np.sin(w) * .75), (np.cos(w) * 1.0, 1.55, np.sin(w) * 1.0), (np.cos(w) * .98, y, np.sin(w) * .98)], je(voll=6, pc=3, q=2)), .035, seg(9, 5, 3), 'metall', GOLD2, 1.) for w in np.arange(4) * TAU / 4 + .78), M()) + ringrohr(.98, .045, y=y); a.teil(licht_(.30, '#8fd0ff', 'aqua', (26, 14, 8)).t(0, y, 0) + rohr([(0, y - .86, 0), (0, y + .86, 0)], .014, 4, 'metall', GOLD, 1.), (0, y, 0), dreht(1))
    for r, ax, sp, ne in ((.90, (1, .2, 0), 1, 0), (.78, (0, .3, 1), -1, 60), (.62, (.5, 1, .2), 2, 25)):
        m = gd([(r - .02, -.05), (r + .02, -.05), (r + .02, .05), (r - .02, .05), (r - .02, -.05)], GOLD, (60, 28, 16), hart=20, hohl=False); m = m + (sum((stern_voll(.055).r(0, 90, 0).t(r + .05, 0, 0).r(0, k * 45, 0) for k in range(8)), M()).stoff('licht') if S.art != 'q' else kugel(.05, 5, 'weiss', '#fff0c0').stoff('licht').t(r + .02, 0, 0)); a.teil(m.r(ne, 0, 90 if r > .85 else 20).t(0, y, 0), (0, y, 0), Motion('starr', spin=sp, axis=ax))
@modell('PyrKnick_Wasseruhr', 'Wasseruhr der Priester', I(P), stufen=2, ao=.35, note='Tropfende Steinuhr: Wasser fällt in das untere Becken, der Zeiger steigt und sinkt; 2,1 m hoch')
def kn_wasseruhr(a):
    a += podest(1.5, .28, 1.0, 3940, '#f6ecd6'); a += block(.62, .95, .62, 3942, '#fbf4e4', .02, 2, ohne='-y').t(-.36, .75, 0) + (fries(.56, .22, 'gold').t(-.36, .9, .316) if nah() else M()); a += dreh(spline([(0, 1.22), (.30, 1.22), (.40, 1.60), (.48, 2.0), (.44, 2.02), (.36, 1.62), (.26, 1.34), (0, 1.32)], je(voll=3, pc=1, q=1), (1, 3, 4)), seg(44, 18, 9), 'stein', '#e8c48c', .1, laengs=False).t(-.36, 0, 0) + reif(.485, 2.0, .05, .02).t(-.36, 0, 0) + (friesring(.43, 1.66, .20, 'gold', 14).t(-.36, 0, 0) if nah() else M())
    a.teil(scheibe_(.42, 1.90, 'weiss', '#5fc8e8', .5, n=(30, 16, 9), mat='aqua').t(-.36, 0, 0), (-.36, 1.9, 0), pulst(.01, 5)); a += gd(spline([(0, .28), (.36, .28), (.42, .42), (.40, .62), (.35, .62), (.35, .46), (0, .42)], je(voll=3, pc=1, q=1), (1, 3, 4, 5)), GOLD2, (40, 16, 9)).t(.42, 0, .05); a.teil(scheibe_(.35, .55, 'weiss', '#5fc8e8', .5, n=(26, 14, 9), mat='aqua').t(.42, 0, .05), (.42, .55, .05), pulst(.02, 6)); a += rohr(spline([(-.02, 1.30, .02), (.20, 1.30, .04), (.38, 1.24, .05), (.42, 1.14, .05)], 3), .03, seg(9, 5, 4), 'metall', GOLD, 1.)
    for k in range(je(voll=4, pc=3, q=2)): a.teil(licht_(.028, '#d8f6ff', 'aqua', (8, 5, 4)).s_(1, 1.7, 1).t(.42, 1.10, .05), (.42, 1.10, .05), Motion('tropfen', bob=.27, bob_c=8, smin=.8, ph=k / 4))
    a.teil(rohr([(-.36, 1.7, 0), (-.36, 2.45, 0)], .014, 4, 'metall', GOLD, 1.) + (zc('ibis', .30, .02).t(-.36, 2.42, 0) if nah() else M()), (-.36, 1.8, 0), Motion('starr', bob=.09, bob_c=1))
@modell('PyrKnick_Apis', 'Heiliger Apis-Stier', I(P), stufen=2, ao=.4, note='Schwarz-weißer Stier mit Sonnenscheibe zwischen den Hörnern, Schweif schwingt; 2,6 m lang')
def kn_apis(a):
    B, W = '#2c2f48', '#f6f0e4'; a += podest(1.1, .45, 2.4, 3950, '#fbf4e4'); y = .45; g = gruppe(.07); E = lambda p, r, c=B, k=.07: g.ei('k', (p[0], y + p[1], p[2]), r, c, k=k); K = lambda L, c=B, k=.06, **o: g.kette('k', [(x, y + q, z, r) for x, q, z, r in L], c, k=k, **o)
    E((0, 1.12, -.35), (.34, .40, .72)); E((0, 1.18, .28), (.36, .44, .44)); K([(0, 1.35, .55, .28), (0, 1.52, .82, .20)]); E((0, 1.50, .98), (.17, .17, .24)); E((0, 1.42, 1.18), (.115, .11, .13), W, .04); E((0, .85, -.2), (.26, .22, .60), W, .08)
    for s in (-1, 1):
        K([(s * .20, .95, .42, .15), (s * .20, .52, .44, .095), (s * .20, .10, .44, .075)]); K([(s * .20, .98, -.78, .20), (s * .21, .55, -.86, .10), (s * .21, .10, -.80, .075)]); E((s * .20, .05, .47), (.095, .06, .12), GOLD, .01); E((s * .21, .05, -.77), (.095, .06, .12), GOLD, .01); K([(s * .15, 1.60, .92, .05), (s * .27, 1.58, .88, .035)], B, .02, sy=.6)
    def malen(PP, N, C, G): q = np.sin(PP[:, 0] * 5 + 1) + np.sin(PP[:, 2] * 4.1 + .6) + np.sin(PP[:, 1] * 5.3); w = (q > .95) & (PP[:, 1] > y + .75) & (PP[:, 1] < y + 1.5) & (PP[:, 2] < .75) & (np.abs(C - lin(B)).sum(1) < .3); C[w] = lin(W); return C, G
    a += bildwerk(g, (-.55, y - .02, -1.2), (.55, y + 1.85, 1.38), .022, (34000, 2300, 620, 200, 100), skal=.6, patina=.05, malen=malen if S.art in ('voll', 'pc') else None); a += sum((rohr(spline([(s * .10, y + 1.66, .94), (s * .30, y + 1.76, .96), (s * .36, y + 2.0, .98), (s * .26, y + 2.18, 1.0)], je(voll=6, pc=3, q=2)), lambda t: .045 * (1 - .75 * t), seg(10, 6, 4), 'metall', GOLD, 1.) for s in (-1, 1)), M()) + halskragen(.20, .34, .12).r(38, 0, 0).t(0, y + 1.42, .62) if nah() else M()
    a.teil(licht_(.22, '#ffc258', 'sonne').s_(1, 1, .28).t(0, y + 2.02, .98), (0, y + 2.02, .98), pulst(.05, 3)); STA.augen(a, .125, y + 1.56, 1.10, .022, '#ffd070', 'sonne'); sw = rohr(spline([(0, 0, 0), (0, -.10, -.14), (.02, -.55, -.18), (0, -.80, -.14)], 4), .026, seg(8, 5, 3), 'stein', B) + kugel(.07, seg(12, 7, 5), 'stein', B).s_(1, 1.8, 1).t(0, -.86, -.14); a.teil(sw.t(0, y + 1.28, -1.02), (0, y + 1.28, -1.02), pendelt(9, 3, (0, 0, 1))) if nah() else None
@modell('PyrKnick_Pavian', 'Pavian des Thoth', I(P), stufen=2, ao=.4, note='Sitzender Pavian mit Mondsichel und leuchtendem Mond, der sich langsam dreht; 2,6 m hoch')
def kn_pavian(a):
    B = '#8fa0c8'; a += podest(1.1, .5, 1.1, 3960, '#fbf4e4'); y = .5; g = gruppe(.07); E = lambda p, r, c=B, k=.07: g.ei('k', (p[0], y + p[1], p[2]), r, c, k=k); K = lambda L, c=B, k=.06, **o: g.kette('k', [(x, y + q, z, r) for x, q, z, r in L], c, k=k, **o)
    E((0, .48, -.12), (.38, .46, .36)); E((0, .92, -.04), (.42, .40, .36)); K([(.0, .30, -.42, .06), (.30, .06, -.36, .055), (.42, .05, .1, .05)])
    for s in (-1, 1): K([(s * .28, .26, .05, .17), (s * .34, .52, .28, .125), (s * .30, .10, .32, .08)]); E((s * .30, .05, .42), (.085, .05, .15)); K([(s * .34, 1.02, .02, .13), (s * .38, .72, .22, .09), (s * .32, .56, .38, .07)]); E((s * .31, .54, .42), (.07, .06, .09))
    rl = (lambda PP: .012 * np.sin(PP[:, 1] * 34 + 3 * np.sin(np.arctan2(PP[:, 0], PP[:, 2]) * 4)) * ((PP[:, 1] > y + .72) & (PP[:, 1] < y + 1.3))) if S.art == 'voll' else None; a += bildwerk(g, (-.62, y - .02, -.62), (.62, y + 1.42, .62), .02, (26000, 1700, 480, 160, 80), skal=.6, patina=.08, hoehe=rl); a += tk('pavian', .85, (9000, 700, 200, 60, 40)).t(0, y + .98, .06); a += platte(mond2d(.36, .35, je(voll=22, pc=12, q=8)), .06, .012, 'metall', GOLD, 1.).r(0, 0, 90).t(0, y + 1.98, .02) + (halskragen(.26, .42, .16).t(0, y + 1.18, .02) if nah() else M()); a.teil(licht_(.20, '#fff6da').t(0, y + 2.02, .03), (0, y + 2.02, .03), pulst(.05, 2)); STA.augen(a, .064, y + .98 + .605 * .85, .06 + .24 * .85, .02, '#ffd070', 'sonne', .3)
def tk(art, s, tri, **k): return GRAB.tierkopf(art, tri=tri, **k).s_(s)
@modell('PyrKnick_Meteorit', 'Eisen vom Himmel', I(P), stufen=2, ao=.3, note='Schwebender Meteorit mit glühenden Rissen über einem Goldkelch, Splitter kreisen; 2,4 m hoch')
def kn_meteorit(a):
    a += podest(1.05, .45, 1.05, 3970, '#fbf4e4'); a += gd(spline([(0, .45), (.30, .45), (.16, .60), (.12, .85), (.30, 1.05), (.44, 1.12), (.40, 1.14), (.26, 1.08), (0, 1.0)], je(voll=4, pc=2, q=1), (1, 6)), GOLD, (36, 16, 9)) + sum((rohr(spline([(np.cos(w) * .38, 1.08, np.sin(w) * .38), (np.cos(w) * .62, 1.35, np.sin(w) * .62), (np.cos(w) * .50, 1.68, np.sin(w) * .50)], 4), lambda t: .035 * (1 - .8 * t), seg(8, 5, 3), 'metall', GOLD, 1.) for w in np.arange(5) * TAU / 5), M()); y = 1.85
    m = klumpen(.60, 3972, '#565068').t(0, y, 0); lo, hi = m.box(); m = m.t(-(lo[0] + hi[0]) / 2, y - (lo[1] + hi[1]) / 2, -(lo[2] + hi[2]) / 2); r_ = (hi - lo) / 2; g = rng(3973); q = sum((spitz_(p, .30) for p in ()), M())
    for i in range(je(voll=9, pc=7, q=4)): w, h_ = g.uniform(0, TAU), g.uniform(-.7, .7); d = A(np.cos(w) * np.sqrt(1 - h_ ** 2), h_, np.sin(w) * np.sqrt(1 - h_ ** 2)); q = q + kristall(.09, .30, 5, 'sonne', ['#ffb050', '#ff8030'][i % 2]).mat(_basis(d)).t(*(A(0, y, 0) + d * r_ * .98))
    a.teil(m + q, (0, y, 0), Motion('starr', spin=1, axis=(.15, 1, 0), bob=.07, bob_c=2)); a.teil(sum((klumpen(.09, 3980 + i, '#6a6478', 3, (900, 70, 30, 12, 10)).t(np.cos(w) * .85, y + .25 * np.sin(i * 2.2), np.sin(w) * .85) for i, w in enumerate(np.arange(je(voll=7, pc=6, q=3)) * TAU / je(voll=7, pc=6, q=3))), M()), (0, y, 0), Motion('starr', spin=-1, bob=.05, bob_c=3))
def klumpen(r, seed, c, n=7, tri=(9000, 900, 240, 80, 50)):
    """Unregelmäßiger Brocken mit Dellen, Mitte im Ursprung."""
    z = rng(seed); g = gruppe(.12 * r)
    g.ei('k', (0, 0, 0), (r * .82, r * .72, r * .78), c)
    for d in z.normal(0, 1, (n, 3)): d = d / np.linalg.norm(d); g.ei('k', tuple(d * r * .55), tuple(r * z.uniform(.32, .5, 3)), c, k=.10 * r)
    for d in z.normal(0, 1, (n + 2, 3)): d = d / np.linalg.norm(d); g.ei('k', tuple(d * r * 1.02), (r * z.uniform(.16, .30),) * 3, c, k=.06 * r, op=1)
    return bildwerk(g, (-r * 1.3,) * 3, (r * 1.3,) * 3, r * .05, tri, skal=.8, patina=0, kein_unten=False)
def _basis(d): d = norm(d[None])[0]; x = np.cross(d, [.31, .2, .93]); x = x / np.linalg.norm(x); return np.stack([x, d, np.cross(x, d)], 1)
def spitz_(p, h): return M()


# ================================================================ Ziegel: Halle der Löwin
P = 'Ziegel'; ZR, G1, BZ = '#b8543a', '#25b0a6', '#c8863c'
@modell('PyrZiegel_Saeule', 'Löwensäule', I(P), stufen=2, ao=.35, note='Rote Säule mit Türkisringen, vier Löwenköpfe tragen die Platte; 5,75 m')
def zi_saeule(a):
    a += gd([(0, 0), (.78, 0), (.80, .10), (.74, .20), (.80, .32), (.62, .42)], G1, (48, 18, 9)) + dreh([(.58, .40), (.52, 1.0), (.48, 4.45)], seg(48, 18, 9), 'mauer', ZR, laengs=True); a += sum((gd([(r, y - h / 2), (r + .05, y - h / 2 + .02), (r + .05, y + h / 2 - .02), (r, y + h / 2)], c, (44, 16, 9)) for r, y, h, c in ((.54, .75, .18, GOLD), (.505, 1.65, .10, G1), (.495, 2.75, .10, G1), (.48, 3.85, .10, G1), (.47, 4.42, .16, GOLD))), M()) + (friesring(.56, 2.2, .72, 'gold', int(je(voll=22, pc=14, q=9)), .55) + friesring(.545, 3.3, .60, 'borte', int(je(voll=22, pc=14, q=9)), .54))
    a += gd(spline([(.46, 4.45), (.46, 4.95), (.60, 5.14), (.72, 5.28)], 2), GOLD, (44, 16, 9)); a += sum((GRAB.loewenkopf(.74, (5000, 340, 100, 40, 25)).t(0, 4.44, .34).r(0, k * 90, 0) for k in range(4)), M()) if nah() else M(); a += block(1.5, .34, 1.5, 4001, '#c8705a', .03, 2).t(0, 5.58, 0) + (sum((fries(1.44, .22, 'borte').t(0, 5.58, .756).r(0, k * 90, 0) for k in range(4)), M()) if nah() else M()) + block(1.1, .16, 1.1, 4002, G1, .02, 0, 'email', g=.35).t(0, 5.36, 0)
@modell('PyrZiegel_Wandbild', 'Wandbild: Löwen am Lebensbaum', I(P), stufen=2, ao=.25, note='Zwei goldene Löwen vor blau glasierten Ziegeln am heiligen Baum; 3,3 × 2,6 m')
def zi_wandbild(a):
    b, h = 3.0, 2.3; a += rahmen(b, h, .15, .16, ZR, 4010); a += kacheln(b, h, 14, 12, ['#184a7c', '#1c5a92', '#144068', '#20649e'], 4012, z=.05, versatz=.5).t(0, .15, 0) if nah() else bildgrund(b, h, '#184a7c', 'email', .3).t(0, .15, .05)
    if not nah(): return
    for s in (-1, 1): l = loewenbild(.60); a += (l.sx() if s > 0 else l).t(s * .66, .62, .07); a += MP.rosette(.24, CREME_).r(90, 0, 0).t(s * 1.14, 1.95, .07) + MP.rosette(.20, GOLD).r(90, 0, 0).t(s * .62, 1.70, .07)
    a += rohr([(0, .45, .09), (0, 1.55, .09)], .06, seg(10, 6, 4), 'metall', GOLD, 1.) + sum((platte(np.array([(-.05, 0), (.05, 0), (.10, .35), (0, .72), (-.10, .35)]), .03, .008, 'email', [G1, KARNEOL][i % 2], .35, unten=False).r(0, 0, w).t(0, 1.5, .08) for i, w in enumerate((-108, -72, -36, 0, 36, 72, 108))), M()) + sum((rohr(spline([(0, y, .09), (s * .16, y + .12, .09), (s * .26, y + .04, .09), (s * .22, y - .05, .09)], 3), .022, seg(7, 4, 3), 'metall', GOLD, 1.) for y in (.75, 1.10) for s in (-1, 1)), M()) + fries(b, .22, 'borte').t(0, .28, .08) + fries(b, .16, 'borte').t(0, 2.35, .08)
@modell('PyrZiegel_Sockel', 'Schausockel aus Ziegel', I(P), stufen=2, ao=.35, note='Vierkantsockel mit Zinnenkranz und Löwenköpfen; 1 m hoch, Platte 0,85 m')
def zi_sockel(a):
    a += block(1.0, .14, 1.0, 4020, G1, .02, 0, 'email', ohne='-y', g=.35).t(0, .07, 0) + block(.80, .72, .80, 4021, ZR, .02, 3, 'mauer').t(0, .50, 0) + block(.94, .14, .94, 4022, '#c8705a', .02, 0).t(0, .92, 0) + (sum(((fries(.78, .16, 'borte').t(0, .76, .406) + GRAB.loewenkopf(.46, (3000, 240, 80, 30, 20)).t(0, .22, .40)).r(0, k * 90, 0) for k in range(4)), M()) if nah() else M())
@modell('PyrZiegel_Haenge', 'Flammenrad', I(P), stufen=2, ao=.2, note='Bronzerad an vier Ketten mit acht Flammen, dreht langsam; 2,3 m lang, 2,2 m breit')
def zi_haenge(a):
    a += haken(); y = -1.9; a += sum((kettenzug(2.0, n=je(voll=13, pc=9)).r(np.degrees(np.arctan2(.92, 1.8)) * 1.0, 0, 0).r(0, k * 90 + 45, 0).t(0, -.06, 0) if S.art in ('voll', 'pc') else rohr([(0, -.06, 0), (np.sin(k * TAU / 4 + .78) * .95, y, np.cos(k * TAU / 4 + .78) * .95)], .014, 3, 'metall', BZ, 1.) for k in range(4)), M()) if False else sum((rohr([(0, -.06, 0), (np.sin(k * TAU / 4 + .78) * .95, y, np.cos(k * TAU / 4 + .78) * .95)], .016, seg(6, 4, 3), 'metall', BZ, 1.) for k in range(4)), M())
    a += gd([(.90, y - .07), (1.0, y - .07), (1.0, y + .07), (.90, y + .07), (.90, y - .07)], BZ, (60, 28, 14), st='metall', g=1., hart=20, hohl=False) + friesring(1.006, y, .11, 'gold', int(je(voll=40, pc=24, q=14))) + sum((rohr([(0, y, 0), (np.cos(w) * .92, y, np.sin(w) * .92)], .03, seg(7, 4, 3), 'metall', BZ, 1.) for w in np.arange(8) * TAU / 8), M()) + gd([(0, y - .30), (.08, y - .22), (.20, y - .08), (.20, y + .08), (.08, y + .16), (0, y + .18)], GOLD, (28, 14, 8))
    n = je(voll=8, pc=8, q=4)
    for k in range(n):
        w = k * TAU / n; p = A(np.cos(w) * 1.02, y + .10, np.sin(w) * 1.02); a += gd([(0, -.10), (.09, -.06), (.12, .02), (0, .02)], GOLD, (16, 8, 5)).t(*p); a.teil(sum((zunge(.32 - .08 * j, .075 - .02 * j, k * 3 + j, *(() if True else ())).t(*(p + A(0, .0, 0))) for j in range(je(voll=2, pc=2, q=1))), M()), tuple(p), flackert(.16, 20 + 2 * (k % 3), ph=k / n))
@modell('PyrZiegel_Sachmet', 'Sachmet, die Löwin', I(P), stufen=2, ao=.4, note='Löwenköpfige Göttin mit Sonnenscheibe, rotem Kleid und Papyruszepter, Augen glühen; 3,9 m hoch')
def zi_sachmet(a):
    a += podest(1.3, .5, 1.3, 4030, '#c8705a', 'borte'); y0, h = .5, 3.0; g = gruppe(.03); H = '#c88850'; p, K, E = STA.goettin(g, y0, h, H, KARNEOL, LAPIS, ((.178, .64, -.015), (.185, .505, .03)), ((.215, .65, -.02), (.232, .665, .080)))
    a += bildwerk(g, (-.85, y0 - .02, -.5), (.9, y0 + .90 * h, .7), .022, (30000, 2300, 560, 190, 100), skal=.6, patina=.06)
    a += dreh([(r * h, y0 + y * h) for r, y in ((.130, .06), (.138, .16), (.140, .30), (.130, .46), (.100, .58), (.108, .70))], seg(72, 20, 10), 'samt', KARNEOL, mod=(lambda th, y: 1 + .02 * np.sin(th * 30)) if S.art == 'voll' else None, laengs=True).s_(1.15, 1, .92) + (sum((reif(q * h * 1.15, y0 + y * h, .06, .03) for q, y in ((.131, .07), (.104, .575))), M()).s_(1, 1, .85) if nah() else M())
    a += tk('loewe', .82, (12000, 900, 240, 70, 45), tuch=None).t(0, y0 + .80 * h, .0) + (halskragen(.16, .46, .24).t(0, y0 + .85 * h, 0) if nah() else M()); a.teil(licht_(.30, '#ff9a40', 'sonne', (30, 16, 9)).s_(1, 1, .25).t(0, y0 + 1.115 * h, -.05), (0, y0 + 1.115 * h, -.05), pulst(.04, 3)); a += (uraeus(.26).t(0, y0 + 1.02 * h, .12) if nah() else M()) + STA.was_stab(2.75, .028).t(.70, y0, .24) + (ankh(.48, .04).t(-.185 * h, y0 + .33 * h, .13) if nah() else M()); STA.augen(a, .087, y0 + .80 * h + .455, .20, .026, '#ffb040', 'sonne')
@modell('PyrZiegel_Streitwagen', 'Goldener Streitwagen', I(P), stufen=2, ao=.35, note='Zweirädriger Kriegswagen mit Köcher, Federn und Löwenschild; 3,0 m lang, 1,7 m breit')
def zi_streitwagen(a):
    r = .58; a += sum((LAG.speichenrad(r, .08, 6, '#b05a34').t(0, 0, 0).t(0, 0, 0) for _ in ()), M()); rad = LAG.speichenrad(r, .08, 6, '#b05a34'); lo, hi = rad.box(); flach = int(np.argmin(hi - lo)); rad = rad if flach == 0 else rad.r(0, 90, 0) if flach == 2 else rad.r(0, 0, 90); lo, hi = rad.box(); rad = rad.t(*(-(lo + hi) / 2))
    a += sum((rad.t(s * .74, r, 0) for s in (-1, 1)), M()) + rohr([(-.84, r, 0), (.84, r, 0)], .04, seg(9, 5, 4), 'metall', GOLD, 1.) + sum((gd([(0, .10), (.07, .06), (.09, 0), (0, 0)][::-1], GOLD).r(0, 0, -90 * s).t(s * .80, r, 0) for s in (-1, 1)), M()) + block(1.05, .06, .80, 4041, '#8a5a30', .01, 3, 'eiche').t(0, r + .08, .10)
    W = np.linspace(-1.75, 1.75, je(voll=26, pc=14, q=8)); wa = lambda y, k=1.: [(np.sin(w) * .52 * k, y, .10 + np.cos(w) * .42 * k) for w in W]; ho = lambda w: .72 - .18 * (abs(w) / 1.75) ** 2; V = np.array([wa(r + .10), [(x, r + .10 + ho(w), z) for (x, _, z), w in zip(wa(0, 1.06), W)]]); m = _netz(V, 'email', KARNEOL, .3, None, .5); aus = m.P * [1, 0, 1] - [0, 0, .1]; fn = np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]]); m.F = m.F[:, ::-1] if (fn * aus[m.F[:, 0]]).sum() < 0 else m.F; m.N = norm(aus); i_ = M(m.P - m.N * .02, -m.N, m.U, m.C * .6, m.G, m.F[:, ::-1]); a += m + i_
    a += rohr([(x, r + .10 + ho(w), z) for (x, _, z), w in zip(wa(0, 1.07), W)], .032, seg(9, 5, 3), 'metall', GOLD, 1.) + (sum((zc(n, .34, .02).t(0, 0, .02).r(0, np.degrees(w), 0).t(np.sin(w) * .54, r + .26, .10 + np.cos(w) * .44) for n, w in (('auge', 0), ('sonne', .85), ('sonne', -.85), ('kobra', 1.5), ('kobra', -1.5))), M()) if nah() else M())
    a += rohr(spline([(0, r + .02, .1), (0, r - .05, .8), (0, r + .25, 1.7), (0, r + .55, 2.2)], 5), .045, seg(10, 6, 4), 'eiche', '#8a5a30') + rohr(spline([(-.65, r + .50, 2.1), (-.35, r + .66, 2.16), (0, r + .56, 2.2), (.35, r + .66, 2.16), (.65, r + .50, 2.1)], 4), .035, seg(8, 5, 3), 'metall', GOLD, 1.); a += rohr([(.62, r + .15, .12), (.72, r + .95, .02)], .085, seg(14, 8, 5), 'email', G1, .35) + (sum((rohr([(.72 + g_ * .04, r + .95, .02 + h_ * .04), (.78 + g_ * .05, r + 1.32, h_ * .06)], .010, 3, 'eiche', '#d8a868') + lochplatte(np.array([(-.03, 0), (0, .10), (.03, 0), (0, -.02)]), [], .01, 'bluete', '#f0e4d0').t(.78 + g_ * .05, r + 1.30, h_ * .06) for g_, h_ in ((0, 0), (1, 1), (-1, 1), (1, -1), (-1, -1))), M()) if S.art in ('voll', 'pc') else M())
    for s in (-1, 1): a.teil(sum((LAG_feder(.55 - .06 * abs(k), .10, [KARNEOL, G1, GOLD][k % 3]).r(0, 0, k * 13) for k in (-2, -1, 0, 1, 2)), M()).t(s * .62, r + .58, 2.1), (s * .62, r + .58, 2.1), pendelt(6, 4, (1, 0, 0), ph=.2 * (s > 0))) if nah() else None
    a += podest(1.95, .06, 2.0, 4045, '#9c4a38', None).t(0, -.02, .1) if False else M()
def LAG_feder(l, b, c): return lochplatte(np.array([(0, 0), (b * .5, l * .45), (b * .35, l * .85), (0, l), (-b * .35, l * .85), (-b * .5, l * .45)]), [], .012, 'bluete', c)
@modell('PyrZiegel_Kessel', 'Bronzekessel auf Löwenfüßen', I(P), stufen=2, ao=.35, note='Dreifuß mit großem Feuer, Löwenköpfe als Henkel; 2,4 m hoch mit Flamme')
def zi_kessel(a):
    a += gd(spline([(0, .62), (.30, .62), (.58, .78), (.72, 1.05), (.70, 1.30), (.80, 1.38), (.80, 1.44), (.66, 1.42), (.60, 1.10), (0, .84)], je(voll=3, pc=1, q=1), (5, 6, 7)), BZ, (52, 20, 10), st='metall', g=1.) + (friesring(.725, 1.16, .20, 'gold', int(je(voll=26, pc=16, q=10)), .70) if nah() else M())
    for k in range(3): m = rohr(spline([(0, 1.0, .66), (0, .72, .86), (0, .35, .72), (0, .10, .84)], je(voll=5, pc=3, q=1)), lambda t: .075 - .02 * np.sin(t * 3), seg(10, 6, 4), 'metall', GOLD2, 1.) + kugel(.11, seg(14, 8, 5), 'metall', GOLD, 1.).s_(1, .6, 1.3).t(0, .06, .88) + (sum((kugel(.04, seg(8, 5, 3), 'metall', GOLD, 1.).t(x, .045, .99) for x in (-.06, 0, .06)), M()) if S.art != 'q' else M()); a += m.r(0, k * 120, 0) + (GRAB.loewenkopf(.46, (3500, 240, 80, 30, 20)).t(0, .92, .52).r(0, k * 120 + 60, 0) if nah() else M())
    feuer(a, (0, 1.30, 0), .56, 1.05, 4050, funken=1)
@modell('PyrZiegel_Thron', 'Löwenthron', I(P), stufen=2, ao=.4, note='Thron zwischen zwei schreitenden Löwen, Rückenlehne mit Sonne und Kobras; 2,7 m hoch')
def zi_thron(a):
    a += podest(1.9, .30, 1.7, 4060, '#c8705a', 'borte'); y = .30; a += block(.95, .50, .95, 4063, '#8a4a30', .02, 0, 'eiche').t(0, y + .27, 0) + block(.98, .10, .98, 4064, GOLD, .02, 0, 'metall', g=1.).t(0, y + .56, 0) + LAG.polster(.84, .84, .14, KARNEOL, 7).t(0, y + .62, .02) + block(.98, 1.55, .14, 4065, GOLD2, .02, 0, 'metall', g=1.).t(0, y + 1.35, -.48)
    for s in (-1, 1): l = loewenbild(.80).r(0, s * 90, 0) if s < 0 else loewenbild(.80).sx().r(0, 90, 0); a += (l.t(s * .60, y + .0, .02) if nah() else M()) + block(.16, .92, 1.0, 4066 + s, '#8a4a30', .02, 0, 'eiche').t(s * .52, y + .46, 0) + block(.20, .08, 1.08, 4068 + s, GOLD, .02, 0, 'metall', g=1.).t(s * .52, y + .94, .02) + (GRAB.loewenkopf(.42, (4000, 260, 90, 30, 20)).t(s * .52, y + .78, .40) if nah() else M()); a += rohr([(s * .52, y + .1, -.48), (s * .52, y + 2.2, -.48)], .06, seg(10, 6, 4), 'metall', GOLD, 1.) + (uraeus(.34).t(s * .30, y + 2.12, -.46) if nah() else M())
    if nah(): fe, so, fl, fr = fluegelsonne(1.7, .46, .05); a += (fe + fl + fr + so).t(0, y + 1.95, -.38) + kacheln(.82, .62, 6, 5, ['#184a7c', G1, '#1c5a92'], 4069, z=0).t(0, y + .95, -.40)
    a.teil(licht_(.15, '#ff9a40', 'sonne').s_(1, 1, .4).t(0, y + 2.36, -.46), (0, y + 2.36, -.46), pulst(.08, 3))
@modell('PyrZiegel_Waffen', 'Waffenständer der Garde', I(P), stufen=2, ao=.35, note='Holzgestell mit Sichelschwertern, Speeren und zwei Langschilden; 2,2 m hoch, 2,2 m breit')
def zi_waffen(a):
    H_ = '#8a5a30'; a += sum((block(.14, .10, .9, 4070 + s, H_, .02, 0, 'eiche').t(s * .95, .05, 0) + block(.12, 1.65, .12, 4072 + s, H_, .015, 0, 'eiche').t(s * .95, .9, 0) + gd([(0, .16), (.06, .10), (.08, .02), (0, 0)][::-1], GOLD, (14, 8, 5)).t(s * .95, 1.72, 0) for s in (-1, 1)), M()) + sum((block(1.96, .10, .10, 4075 + i, H_, .015, 0, 'eiche').t(0, y, .02) for i, y in enumerate((.45, 1.45))), M())
    for i, x in enumerate((-.62, -.31, .0, .31, .62) if S.art != 'q' else (-.45, 0, .45)): a += rohr([(x, .10, .16), (x * 1.06, 2.05, .02)], .018, seg(7, 4, 3), 'eiche', '#c89058') + platte(np.array([(0, -.02), (.06, .10), (0, .34), (-.06, .10)]), .02, .006, 'metall', '#e8e0d0' if i % 2 else GOLD, 1.).t(x * 1.06, 2.05, .02) + LAG.quaste((x * 1.05, 1.98, .04), .14, KARNEOL) if nah() else M()
    kh = np.array([(-.02, 0), (.02, 0), (.03, .30), (.13, .42), (.20, .58), (.18, .76), (.06, .90), (.11, .74), (.11, .60), (.03, .47), (-.03, .34)]); a += sum((platte(kh, .025, .006, 'metall', '#f0d8a0', 1.).r(0, 0, -14).t(.05, .56, .20) if s > 0 else platte(kh, .025, .006, 'metall', '#f0d8a0', 1.).r(0, 0, -14).sx().t(-.05, .56, .23) for s in (-1, 1)), M()) if nah() else M()
    for s in (-1, 1):
        n = je(voll=14, pc=8, q=5); q = np.array([(-.30, 0), (.30, 0), (.30, .80)] + [(np.cos(w) * .30, .80 + np.sin(w) * .26) for w in np.linspace(0, np.pi, n)][1:-1] + [(-.30, .80)]); a += (platte(q, .05, .012, 'email', KARNEOL if s < 0 else '#184a7c', .3) + rohr([(p[0] * .97, p[1] * .985 + .01, .03) for p in np.vstack([q, q[:1]])], .022, seg(7, 4, 3), 'metall', GOLD, 1.) + (GRAB.loewenkopf(.34, (3000, 200, 70, 30, 20)).t(0, .44, .0) if nah() else M())).r(-14, 0, 0).t(s * .62, .04, .52)
@modell('PyrZiegel_Loewe', 'Ruhender Wächterlöwe', I(P), stufen=2, ao=.4, note='Liegender Löwe auf Ziegelsockel, Mähne vergoldet, der Schweif schlägt; 2,7 m lang')
def zi_loewe(a):
    a += podest(1.2, .5, 2.7, 4080, ZR, 'borte', '#c8705a'); k = .245; c = '#e0a058'; g2 = STA.loewe(gruppe(.03), c, schwanz=False); m = bildwerk(g2, (-2.6, .75, -6.3), (2.6, 4.0, 6.0), .075, (34000, 2000, 560, 180, 90), skal=.2, patina=.05).s_(k); lo, hi = m.box(); a += m.t(0, .5 - lo[1], -.05); a += GRAB.loewenkopf(1.05, (14000, 1000, 260, 70, 45)).t(0, .5 + .36, .28 if True else 0) + (halskragen(.24, .42, .18).t(0, 1.05, .32) if nah() else M()); sw = rohr(spline([(0, 0, 0), (.22, .02, -.12), (.40, .10, .10), (.42, .26, .34)], 5), .038, seg(9, 5, 4), 'stein', c) + kugel(.085, seg(12, 7, 5), 'metall', GOLD2, 1.).s_(1, 1, 1.4).t(.42, .30, .38); a.teil(sw.t(0, .62, -1.22), (0, .62, -1.22), pendelt(10, 3, (0, 1, 0))) if nah() else None
    STA.augen(a, .111, .86 + .583, .28 + .27, .026, '#ffb040', 'sonne')

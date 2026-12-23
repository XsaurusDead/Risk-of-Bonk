"""Rezeptbuch der Prunk-Skins: jede Funktion in k_*.py baut eine ganze Figur und nennt Titel, Bewegungsstile und Spieleffekte."""
from tracht import *
import prunkbew as PB
from prunk import _schulter, _motiv, _flocke, _umachse
from figur import _stern3
REZ = {}
def auge_ball(w, kn, o):
    """Schwebendes Dämonenauge mit Lidern und Dornen."""
    p = w.p; R = o.gr; w.teil(kugelteil(o.c, R * .80, '#f0dce8', 26), kn, lambda P, N, C: (lambda d: misch(misch(misch(C, '#a03060', .5 * maske(np.abs(np.sin(np.arctan2(((P - o.c) @ o.A[:, 1]), ((P - o.c) @ o.A[:, 0])) * 9 + 3 * d / R)), .16, .02) * maske(d, R * .45, R * .7)), p['G'], maske(d, R * .44, R * .40)), '#12040f', maske(np.hypot(((P - o.c) @ o.A[:, 0]) * 2.6, (P - o.c) @ o.A[:, 1]), R * .34, R * .30)))(np.linalg.norm((P - o.c) - np.outer((P - o.c) @ o.A[:, 2], o.A[:, 2]), axis=1) + 9 * ((P - o.c) @ o.A[:, 2] < 0)), lambda P, N, C: C * (.75 * maske((P - o.c) @ o.A[:, 2], R * .45, R * .6))[:, None])
    for s in (1, -1): w.teil(o.m(dreh(spline([(.86, 0), (.80, .32), (.52, .68), (0, .88)], 4), 30, 'leder', p['D'], laengs=False).r(s * 90 - 90 - s * 34 if s > 0 else 180 + 34 - 0, 0, 0) if False else dreh(spline([(.90, .10), (.80, .42), (.52, .74), (0, .92)], 4), 30, 'leder', p['A'], laengs=False).r(-24 if s > 0 else 180 + 24, 0, 0)), kn)
    [w.teil(dorn(o.c + o.d(np.sin(a), np.cos(a), -.35) * R * .82, o.c + o.d(np.sin(a), np.cos(a), -.55) * R * 1.55, R * .16, p['D'], p['L'], n=6, seg=4, stoff='knochen'), kn) for a in np.arange(9) * TAU / 9]
def koerper(w, aermel=1.0, **k):
    """Körper der Runenmagier; der Umhang fällt weiter hinten, damit lange Röcke nicht durchstechen."""
    import figur; w.aer = aermel; w.mantel = k.get('schulter', 'mantel'); alt = figur.bahn
    if k.get('umhang') is not None and 'Train' not in w.P: w.knochen('Train', 'Body', (0, w.P['Arm1'][1] + .035, -.179))   # Tiko trägt sonst keinen Umhang
    def bahn(w_, uf, ug, *a, **e):
        if a[2:4] == (26, 30): u0 = uf; uf = lambda u, v: u0(u, v) - np.stack([0 * u, 0 * u, (.012 + .060 * u) * w.breit], -1)
        return alt(w_, uf, ug, *a, **e)
    figur.bahn = bahn
    try: figur.koerper(w, aermel=aermel, **k)
    finally: figur.bahn = alt
def flocke_(w, kn, c, n, r):
    n = norm(a3(n)); x = norm(np.cross((0, 1, 0), n) + 1e-9); y = np.cross(n, x); [w.teil(_flocke(w, r, .012).mat(np.stack([x * k, y, n * k], 1)).t(*(a3(c) + n * .002 * k)), kn, None, leucht(w, .6), rund=False) for k in (1, -1)]
def spinne(w, kn, o):
    """Kleine Kristallspinne mit leuchtendem Leib."""
    p = w.p; w.teil(kugelteil(o.v(0, .05, -.45), (.42 * o.gr, .40 * o.gr, .48 * o.gr), '#ffffff', 18), kn, lambda P, N, C: misch(misch(C, p['A'], 1), p['G'], maske(np.abs((P - o.c) @ o.A[:, 0]), .13 * o.gr, .06 * o.gr) * maske(np.sin(((P - o.c) @ o.A[:, 2]) / o.gr * 14), .0, .4)), lambda P, N, C: C * .5); w.teil(kugelteil(o.v(0, 0, .12), .24 * o.gr, p['D'], 14), kn); [auge_(w, kn, o, s * x, y, .30, r) for s in (1, -1) for x, y, r in ((.09, .05, .065), (.17, .12, .045))]
    for s in (1, -1): [w.teil(rohr(spline(a3([o.v(s * .16, 0, .10 - .12 * j), o.v(s * .60, .42, .34 - .30 * j), o.v(s * 1.0, -.30, .55 - .48 * j)]), 4), lambda t: .055 * o.gr * (1 - .6 * t), 6 / S.q, 'knochen', p['D']), kn) for j in range(4)]
def prunk(name, skin, titel, text, bew=(), fx=None, p=None, hoch=0.0, hand_=None):
    """bew = (ruhe, lauf, stoss, jubel, auftritt, pose); fx = Effekte im Spiel (siehe v2/js/prunk.js)."""
    def deko(f):
        def bau(tri): w = Magier(name, titel, {**PAL[skin], **(p or {})}, tri=tri); w.takt, w.zauber = [], []; KM.hand(w, *(hand_ or ())); f(w); PB.alle(w, *bew, hoch=hoch); return w
        REZ[f'{name}_{skin}'] = dict(name=name, skin=skin, titel=titel, text=text, bew=bew, fx=fx or {}, hoch=hoch, bau=bau, p={**PAL[skin], **(p or {})}); return f
    return deko

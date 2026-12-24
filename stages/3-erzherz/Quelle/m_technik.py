"""Bergwerkstechnik: Türstöcke, Verzug, Gleise, Loren, Drehplatte, Dampfwinde, Bohrer, Dampfrohr, Förderkorb, Grubenlampen, Feuerkorb, Ketten, Leiter, Holz, Fallen- und Brückenteile.
Gekoppelte Teile (Kurbel und Kreuzschleife, Ritzel und Zahnrad): Das Spiel versetzt den Takt je Teil nach dem Ort des Drehpunkts (rfmove.js: floor(x·3,1), floor(z·3,1), floor(y·2)).
Darum tragen sie denselben Drehpunkt oder liegen senkrecht übereinander in derselben halben Höhenstufe; sonst liefen die Zähne im Spiel auseinander."""
from gruben import *
from asset import Motion

HOLZ3, SEILC, GLUT = '#ccb09a', '#e0c090', '#ff8a20'
A_ = lambda *v: np.array(v, float)


# ---------------------------------------------------------------- Bauteile
_quader0, _beschlag0 = quader, beschlag
def quader(sx, sy, sz, stoff='eiche', f=0.01, *a, **k):
    """Wie im Baukasten; dünne Leisten verlieren in der PC-Fassung die Fase."""
    return _quader0(sx, sy, sz, stoff, 0 if S.art != 'voll' and sorted((sx, sy, sz))[1] < .16 else f, *a, **k)
def beschlag(p, q, b, d, breite=0.05, c=EIS, dick=0.008, niet=True, **k):
    """Schmale Bänder tragen in der PC-Fassung keine Nieten."""
    return _beschlag0(p, q, b, d, breite, c, dick, niet and (S.art == 'voll' or breite > .09), **k)
def zug(b, h, d, c=EIS, stoff='eisen', g=0.35, f=0.006, **k): return quader(b, h, d, stoff, f if S.art == 'voll' else 0, k.pop('ax', None), c, g=g, **k)
def achse(m, p, r): return m.mat(hoch((0, 0, 0), r)).t(*p)
def _duenner(P, tol):
    """Profil ausdünnen (Douglas-Peucker): Punkte streichen, die weniger als tol neben der Sehne liegen."""
    P = [tuple(p) for p in P]
    if len(P) < 3: return P
    a, b = A_(*P[0]), A_(*P[-1]); l = np.linalg.norm(b - a); q = A_(*P[1:-1]).reshape(-1, 2) - a; d = np.abs(q[:, 0] * (b - a)[1] - q[:, 1] * (b - a)[0]) / l if l > 1e-9 else np.linalg.norm(q, axis=1); i = int(np.argmax(d)) + 1
    return _duenner(P[:i + 1], tol)[:-1] + _duenner(P[i:], tol) if d[i - 1] > tol else [P[0], P[-1]]
def rund(prof, n=(28, 12, 8), stoff='eisen', c=EIS, g=0.4, hart=30, laengs=False, **k):
    if S.art != 'voll' and len(prof) > 4: prof = _duenner(prof, max(p[0] for p in prof) * je(pc=.025, q=.07, pcf=.13, qf=.13))
    if S.art == 'q': R = max(p[0] for p in prof); n = (n[0], n[1], min(n[2], 5 if R < .06 else 6 if R < .13 else 8 if R < .26 else 10))
    return dreh(prof, voll_(je(voll=n[0], pc=n[1], q=n[2], pcf=max(4, n[2] - 2), qf=max(4, n[2] - 3))), stoff, c, g, hart=hart, laengs=laengs, **k)
class Gleichtakt(Motion):
    """Bewegung ohne Ortsversatz: ein 15. Wert in mov (1) sagt dem Spiel, dass das Teil in der reinen Weltzeit läuft (rfmove.js: rfD.w negativ).
    Für Zahnräder und Schleifen, die auf jeder Bodenhöhe ineinandergreifen müssen, und für Teile, die das Spiel selbst bewegt."""
    def mov(s): return super().mov() + [1.0]
def bauchreif(r, d, b, y, n):
    """Gewölbter Messingreif um einen Kessel (Achse y, Höhe y), n = Eckenzahl des Kessels, sonst schneiden sich die Vielecke."""
    return rund([(r - .004, y - b / 2), (r + d, y - b / 2), (r + d, y + b / 2), (r - .004, y + b / 2)] if S.art == 'voll' else [(r, y - b / 2), (r + d, y), (r, y + b / 2)], n, 'metall', MESSING, .9)
def dreht_(rev, axis): return Gleichtakt('starr', spin=rev, axis=axis)
def _ganz(a, mo, piv=(0, 0, 0)):
    """Alles bisher Gebaute wird ein einziges bewegtes Teil: Bewegung ohne zusätzlichen Zeichenaufruf."""
    m = a.fest; a.fest = M(); a.teil(m, piv, mo)


_bolzen0 = bolzen
def bolzen(L, r=0.016, c=EIS3, form='rund'):
    """Bolzenköpfe; in der PC-Fassung als sparsamer Fünfkant, auf der Quest keine."""
    if S.art == 'voll': return _bolzen0(L, r, c, form)
    if S.art != 'pc': return M()
    m = dreh([(0, r * .60), (r, 0)], voll_(5), 'metall' if form == 'rund' else 'eisen', c, .7, hart=40, laengs=False).r(90, 0, 0); return sum((m.mat(drehen(n)).t(*p) for p, n in L), M())


def reif(p, r_, r, breite=0.06, c=EIS, dick=0.010, n=(30, 12, 8), stoff='eisen', g=0.35):
    """Eisenreif um ein Rundholz oder Rohr: Mitte p, Achse r_."""
    if S.art == 'q' or S.art == 'pc' and dick < .013: return achse(rund([(r + dick, -breite / 2), (r + dick, breite / 2)], n, stoff, c, g), p, r_)
    return achse(rund([(r - 0.004, -breite / 2), (r + dick, -breite / 2), (r + dick, breite / 2), (r - 0.004, breite / 2)], n, stoff, c, g), p, r_)
def welle(p, q, r, c=STAHL, n=(20, 9, 6), stoff='metall', g=0.8):
    p, q = A_(*p), A_(*q); L = np.linalg.norm(q - p)
    if S.art == 'q': return achse(dreh([(r, 0), (r, L)], voll_(min(n[2], 4)), stoff, c, g, hart=60, laengs=False), p, q - p)
    return achse(rund([(0, 0), (r * 0.8, 0), (r, r * 0.25), (r, L - r * 0.25), (r * 0.8, L), (0, L)] if S.art == 'voll' else [(0, 0), (r, 0), (r, L), (0, L)], n, stoff, c, g), p, q - p)
def kranzpunkte(n, r, ph=0.0): w = np.arange(n) * TAU / n + ph; return np.stack([np.cos(w) * r, np.sin(w) * r], 1)
def flansch(p, r_, r, d=0.03, c=EIS2, z=8, g=0.4, br=0.012, bc=MESSING):
    """Flanschscheibe mit Schraubenkranz, Mitte p, Achse r_."""
    m = rund([(0, -d / 2), (r, -d / 2), (r, d / 2), (0, d / 2)], (32, 14, 8), 'eisen', c, g); m = m + bolzen([((x, d / 2, y), (0, 1, 0)) for x, y in kranzpunkte(z, r * 0.84)] + ([((x, -d / 2, y), (0, -1, 0)) for x, y in kranzpunkte(z, r * 0.84)] if S.art == 'voll' else []), br, bc, 'sechs'); return achse(m, p, r_)
def rohr_(P, r, c=EIS, n=(18, 9, 6), stoff='eisen', g=0.4, k=6, **kw): return rohr(spline(P, je(voll=k, pc=max(2, round(k * .38)), q=2, pcf=1, qf=1) / min(1, S.q * 1.1)) if len(P) > 2 else P, r, voll_(je(voll=n[0], pc=n[1], q=n[2], pcf=4, qf=4)), stoff, c, g, **kw)


def lochplatte(A, I, d, stoff='eisen', c=EIS, g=0.4, seiten='vhai'):
    """Ebener Kranz zwischen zwei Umrissen gleicher Punktzahl, Mitte bei z = 0, Dicke d (Zahnkränze, Radkränze)."""
    n = len(A); A2, I2 = np.roll(A, -1, 0), np.roll(I, -1, 0); s = np.r_[0, np.cumsum(np.linalg.norm(A2 - A, axis=1))]; hh = STREIFEN[stoff][3] * 0.96; u0 = zuf(); out = M(); z = lambda P, h: np.c_[P, np.full(n, h)]
    def flach(p0, p1, q0, q1, N, w):
        P = np.concatenate([p0, p1, q1, q0]); i = np.arange(n); F = np.vstack([np.stack([i, i + n, i + 2 * n], 1), np.stack([i, i + 2 * n, i + 3 * n], 1)]); NN = np.concatenate([N] * 4); fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); um = (fn * NN[F[:, 0]]).sum(1) < 0; F[um] = F[um][:, ::-1]
        return M(P, NN, uv(stoff, np.r_[s[:-1], s[1:], s[1:], s[:-1]], np.r_[np.zeros(2 * n), np.full(2 * n, min(w, hh))], u0), None, np.full(4 * n, g), F)
    w = float(np.linalg.norm(A - I, axis=1).mean()); nz = np.tile([0, 0, 1.0], (n, 1)); kn = lambda P, Q: norm(np.c_[(Q - P)[:, 1], -(Q - P)[:, 0], np.zeros(n)])
    out = flach(z(A, d / 2), z(A2, d / 2), z(I, d / 2), z(I2, d / 2), nz, w) if 'v' in seiten else M()
    if 'h' in seiten: out = out + flach(z(A, -d / 2), z(A2, -d / 2), z(I, -d / 2), z(I2, -d / 2), -nz, w)
    out = out + flach(z(A, d / 2), z(A2, d / 2), z(A, -d / 2), z(A2, -d / 2), kn(A, A2), d)
    if 'i' in seiten: out = out + flach(z(I, d / 2), z(I2, d / 2), z(I, -d / 2), z(I2, -d / 2), -kn(I, I2), d)
    out.C = out.C * (1 + zuf(-.05, .05)); return out.f(c)


def zahnrad(r, z, b, c=EIS, speichen=5, nabe=MESSING, ph=0.0, seiten='vhai'):
    """Zahnrad in der xy-Ebene, Teilkreis r, z Zähne; Zahn 0 liegt beim Winkel ph (Grad)."""
    p = TAU / z; mo = 2 * r / z; ra, rf = r + mo * 0.92, r - mo * 1.12; w0 = np.radians(ph) + np.arange(z) * p
    if fern(): return rund([(0, -b / 2), (r, -b / 2), (r, b / 2), (0, b / 2)], (12, 8, 7), 'eisen', c).r(90, 0, 0)
    V = [(-.31, rf), (-.21, r), (-.11, ra), (.11, ra), (.21, r), (.31, rf)] if S.art == 'voll' else [(-.20, ra), (.20, ra), (.5, rf)] if S.art == 'pc' else [(-.25, ra), (.25, rf)]
    w = np.concatenate([[a + q * p for q, _ in V] for a in w0]); R = np.tile([q for _, q in V], z); A = np.stack([np.cos(w) * R, np.sin(w) * R], 1); voll_scheibe = speichen == 0; ri = r * (0.24 if voll_scheibe else 0.80); I = np.stack([np.cos(w) * ri, np.sin(w) * ri], 1); m = lochplatte(A, I, b, c=c, seiten=seiten)
    for i in range(speichen): m = m + zug(ri - r * 0.12, r * 0.13, b * 0.6, c).t((ri + r * 0.12) / 2, 0, 0).r(0, 0, i * 360 / speichen + 11)
    return m + rund([(0, -b * 0.8), (r * 0.26, -b * 0.8), (r * 0.26, b * 0.8), (r * 0.16, b * 1.0), (0, b * 1.0)], (22, 10, 7), 'metall', nabe, 0.9).r(90, 0, 0)


def rad_(r, b, sp, c=EIS, nabe=.28, spur=None, voll=False):
    """Gussrad; auf der Quest eine gewölbte Scheibe mit Nabe."""
    if S.art in ('q', 'pcf', 'qf') and not voll:
        n = je(q=8, pcf=5, qf=5); P = [(r, -b / 2), (r, b / 2), (0, b / 2)] if fern() else [(r * .28, -b * .15), (r, -b / 2), (r, b * .22 if spur else b / 2)] + ([(spur, b * .30), (spur, b / 2)] if spur and S.art == 'q' else []) + [(r * .28, b * .15)]; return (dreh(P, voll_(n), 'eisen', c, .45, hart=25, laengs=False) + (dreh([(r * .34, b * .1), (0, b * .70)], voll_(5), 'metall', MESSING, .8, hart=30, laengs=False) if S.art == 'q' else M())).r(0, 0, -90)
    if not voll: return rad(r, b, sp, c=c, nabe=nabe, spur=spur)
    P = [(r * .30, -b * .1), (r * .80, -b * .30), (r, -b / 2), (r, b * .22 if spur else b / 2)] + ([(spur, b * .30), (spur, b / 2)] if spur else []) + [(r * .80, b * .30), (r * .30, b * .1)]
    return (dreh(P, voll_(je(voll=36, pc=12, q=9, pcf=6, qf=6)), 'eisen', c, .45, hart=25, laengs=False) + dreh([(0, -b * .55), (r * .32, -b * .5), (r * .32, b * .5), (0, b * .55)], voll_(je(voll=24, pc=8, q=6, pcf=4, qf=4)), 'metall', MESSING, .8, hart=30, laengs=False) + (_bolzen0([((x, e * b * .24, y), (0, e, 0)) for x, y in kranzpunkte(6, r * .56) for e in (-1, 1)], r * .075, EIS3) if S.art == 'voll' else M())).r(0, 0, -90)


def handrad(r, c=ROT, sp=5):
    """Absperrrad in der xy-Ebene mit gewelltem Griffkranz."""
    k = je(voll=60, pc=16, q=9, pcf=8, qf=8); a = np.linspace(0, TAU, k + 1); w = 1 + (0.02 * np.cos(a * 15) if S.art == 'voll' else 0); m = rohr(np.stack([np.cos(a) * r * w, np.sin(a) * r * w, 0 * a], 1), r * 0.10, voll_(je(voll=10, pc=5, q=3, pcf=3, qf=3)), 'lack', c, 0.3, geschlossen=True)
    sp = sp if S.art != 'q' else 3
    for i in range(sp): b = i * TAU / sp; m = m + rohr(np.array([[0, 0, 0.02], [np.cos(b) * r * .5, np.sin(b) * r * .5, 0.012], [np.cos(b) * r, np.sin(b) * r, 0]]), r * 0.065, voll_(je(voll=8, pc=5, q=3)), 'lack', c, 0.3, zu=False)
    return m + rund([(0, -.02), (r * .20, -.02), (r * .20, .025), (r * .12, .04), (0, .04)], (18, 8, 6), 'metall', MESSING, 0.9).r(90, 0, 0)


def uhr(a, p, r, blick=0.0, zeig=20, nick=0.0, seed=1):
    """Druckmesser, Schauseite +z (um blick gedreht): Messinggehäuse, Teilung, rotes Feld; der Zeiger zittert."""
    dr = lambda m: m.r(nick, 0, 0).r(0, blick, 0).t(*p); m = rund([(0, -.035), (r * .9, -.035), (r * 1.08, -.01), (r * 1.12, .012), (r * 1.0, .026), (r * .92, .010)], (32, 11, 7), 'metall', MESSING, 0.9).r(90, 0, 0) + rund([(r * .94, .009), (0, .009)], (28, 11, 7), 'papier', '#fff4dc', 0).r(90, 0, 0)
    if fern(): a += dr(m); return
    for i, w in enumerate(np.linspace(225, -45, je(voll=19, pc=4, q=0))): g = i % 3 == 0; l = r * (.20 if g else .12); q = np.radians(w); m = m + quader(l, r * (.045 if g else .028), .003, 'weiss', 0, 0, '#c02818' if w < 10 else '#2a2430').r(0, 0, w).t(np.cos(q) * (r * .84 - l / 2), np.sin(q) * (r * .84 - l / 2), .011)
    a += dr(m); z = platte(np.array([[-r * .22, -r * .05], [r * .70, 0], [-r * .22, r * .05]]), .004, 0, 'weiss', '#1c1820').r(0, 0, 110 - zeig).t(0, 0, .016) + rund([(0, .024), (r * .10, .022), (r * .10, .010)], (12, 6, 5), 'metall', MESSING, .9).r(90, 0, 0)
    n = rot(0, blick, 0) @ rot(nick, 0, 0) @ A_(0, 0, 1); a.teil(dr(z), p, pendelt(9, 14 + seed % 3 * 4, n, ph=.13 * seed))


def wolke(gr, seed=1, c='#e8e6f0'):
    g = np.random.default_rng(seed); n = je(voll=6, pc=2, q=1); m = M()
    for i in range(n): v = g.uniform(-1, 1, 3) * gr * .6 * (i > 0); m = m + kugel(gr * (1 if i == 0 else g.uniform(.5, .8)), voll_(je(voll=14, pc=7, q=6)), 'papier', c).t(*v)
    m.C = np.clip(m.C * (0.86 + 0.18 * np.clip((m.P[:, 1:2]) / gr, -1, 1)), 0, 1); return m
def dampf(a, p, h=.6, gr=.06, n=3, cyc=4, c='#e8e6f0', seed=1):
    """Dampf- oder Rauchballen, die aus p aufsteigen."""
    if S.art != 'voll': return   # im Spiel steigt weicher Rauch aus Teilchen auf (erzherz.js, rauchen)
    for i in range(n): mo = dampft(h, cyc, 1.7, ph=i / n); _frei(a, mo); a.teil(wolke(gr, seed * 7 + i, c).t(*p), p, mo)
def _frei(a, mo):
    """In Ruhe stecken alle Ballen im Schlot: beim Schattenbacken gelten sie als lose, sonst würden sie braun und verdunkelten den Schlot."""
    if 'backen' in vars(a): a._lose.append(mo); return
    a._lose = [mo]; alt = a.backen
    def neu(*x, **k):
        L = a._lose; art = [q.kind for q in L]; del a.backen, a._lose
        for q in L: q.kind = 'blaettern'
        try: return alt(*x, **k)
        finally:
            for q, w in zip(L, art): q.kind = w
    a.backen = neu


def zunge(h, b, ph=0.0, hell='#fff4a8', c='#ff9a28', dunkel='#ff5a10'):
    """Flammenzunge: unten bauchig, nach oben gedreht und spitz, innen heller."""
    k = je(voll=16, pc=7, q=4, pcf=3, qf=3); t = np.linspace(0, 1, k + 1); x = .16 * h * np.sin(t * 4.2 + ph) * t ** 1.2; z = .12 * h * np.cos(t * 3.6 + ph * 1.7) * t ** 1.2; R = lambda s: b * np.sin(np.pi * np.clip(s, 0, 1) ** .55) ** .8 * (1 - .35 * s) + 1e-4 * (s < .999); n = je(voll=12, pc=6, q=4, pcf=4, qf=3)
    q = np.array([[np.cos(w) * (1 + .22 * np.cos(3 * w + ph)), np.sin(w) * (1 + .22 * np.cos(3 * w + ph))] for w in np.arange(n) * TAU / n]) if S.art == 'voll' else None
    m = rohr(np.stack([x, t * h, z], 1), R, voll_(n), 'weiss', None, 0, quer=q, dreh_=.35 if S.art == 'voll' else 0, zu=False); s = np.clip(m.P[:, 1] / h, 0, 1); m.C = rampe([dunkel, c, hell, c, dunkel], s); return m.stoff('flamme')


def feuer(a, p, r, h, n, seed=1, funk=6):
    """Loderndes Feuer aus einzelnen Zungen, die jede für sich flackern und sich neigen."""
    g = np.random.default_rng(seed); z = je(voll=n, pc=min(n, 7), q=min(n, 5), pcf=3, qf=2)
    for i in range(z):
        d = r * (0 if i == 0 else .62 if i < 4 else .92); w = i * 2.4; q = (p[0] + np.cos(w) * d, p[1], p[2] + np.sin(w) * d); hh = h * (1 if i == 0 else g.uniform(.62, .86) if i < 4 else g.uniform(.38, .55)); m = zunge(hh, r * (.42 if i < 4 else .28), g.uniform(0, 6)).t(*q)
        if fern(): a += m
        else: a.teil(m, q, flackert(.13, 13 + i * 5 % 9, ph=i * .37 % 1, osc=5, osc_c=6 + i % 5, axis=(np.sin(w), 0, np.cos(w) + .01)))
    if nah(): funken(a, [(p[0] + np.cos(i * 2.1) * r * .6, p[1] + h * .55 + .08 * i, p[2] + np.sin(i * 2.1) * r * .6) for i in range(funk)], 'flamme', '#ffd070', .009, .55, 4, seed)
    a.licht.append((p[0], p[1] + h * .45, p[2]))


def glutkohle(p, r, n, seed=1, gr=(.03, .055)):
    g = np.random.default_rng(seed); m = M()
    for i in range(je(voll=n, pc=n // 6, q=n // 14, pcf=0, qf=0)): w, d = i * 2.4, r * np.sqrt((i + .5) / n); s = g.uniform(*gr) * je(voll=1, pc=1.4, q=1.8); k = brocken_((s, s * .8, s), seed * 90 + i, 6, '#5c5058' if i % 3 == 0 else '#ff7a20').r(0, g.uniform(0, 360), 20); m = m + (k if i % 3 == 0 else k.stoff('gluehen')).t(p[0] + np.cos(w) * d, p[1] + g.uniform(-.01, .02), p[2] + np.sin(w) * d)
    return m


def kohle(n, b, t, h, gr, seed):
    """Kohleladung: voll und PC aus Brocken, auf der Quest und in der Ferne ein kantiger Berg mit wenigen Brocken."""
    if S.art in ('voll', 'pc'): return haufen(n, b, t, h, gr, seed)
    g = np.random.default_rng(seed); k = je(q=8, pcf=6, qf=5); L = [(1, -.03), (.72, .42), (.36, .86)] if S.art == 'q' else [(1, -.03), (.55, .66)]; R = [np.stack([np.cos(w) * r * b * g.uniform(.88, 1.06, k), y * h + g.uniform(-.10, .10, k) * h * (y > 0), np.sin(w) * r * t * g.uniform(.88, 1.06, k)], 1) for i, (r, y) in enumerate(L) for w in (np.arange(k) * TAU / k + i * .4,)]; T = []
    for A, B in zip(R[:-1], R[1:]): T += [(A[i], B[i], A[(i + 1) % k]) for i in range(k)] + [(B[i], B[(i + 1) % k], A[(i + 1) % k]) for i in range(k)]
    T += [(R[-1][i], A_(0, h, 0), R[-1][(i + 1) % k]) for i in range(k)]; V = np.array(T).reshape(-1, 3); N = np.cross(V[1::3] - V[::3], V[2::3] - V[::3]); s = np.where(N[:, 1] < 0, -1, 1); F = np.arange(len(V)).reshape(-1, 3); F[s < 0] = F[s < 0][:, ::-1]; N = np.repeat(norm(N * s[:, None]), 3, 0)
    m = M(V, N, uv('kohle', V[:, 0] + .4 * V[:, 1], V[:, 2] + 3), None, np.full(len(V), .4), F).f('#6c6a80'); m.C = m.C * np.repeat(g.uniform(.55, 1.35, len(F)), 3)[:, None]
    for i in range(je(q=min(4, n), pcf=0, qf=0)): w, d = i * 2.4 + .5, .35 + .12 * i; q = gr[1] * 1.5; m = m + brocken_((q, q * .75, q * .9), seed * 9 + i, 6).r(0, g.uniform(0, 360), 15).t(np.cos(w) * d * b, h * (1 - d) ** .7 + q * .15, np.sin(w) * d * t)
    return m
def glimmer(a, L, seed=1):
    """Glimmendes Erz in der Ladung: jeder Brocken atmet in eigenem Takt. L = [(Ort, Größe)]; nur voll und PC (eigener Leuchtstoff)."""
    for i, (p, s) in enumerate(L): a.teil(brocken_((s, s * .8, s), seed + i, 6, ['#ffb43a', '#ff9428', '#ffd070'][i % 3]).stoff('gluehen').t(*p), p, pulst(.10, 3 + i % 4, ph=.29 * i % 1))
def kruemel(a, L, seed=1):
    """Rieselnde Krümel: lösen sich bei p und fallen um h. L = [(Ort, Höhe)]."""
    if S.art not in ('voll', 'pc'): return
    g = np.random.default_rng(seed)
    for i, (p, h) in enumerate(L): r = g.uniform(.010, .016); a.teil(dreh([(0, r), (r * .9, r * .1), (0, -r * .8)], voll_(je(voll=6, pc=4)), 'stein', [FELS2, '#a08a70'][i % 2], hart=20, laengs=False).t(*p), p, Motion('tropfen', bob=h / 2, bob_c=7 + 2 * (i % 3), smax=1.0, ph=.31 * i % 1))
def spinne(s=.05, c=NAVY, c2=AQ):
    """Kleine Höhlenspinne, Bauch bei −x, steht auf y = 0."""
    v = S.art == 'voll'; m = kugel(s * .34, voll_(je(voll=16, pc=6)), 'chitin', c, .4).s_(1.3, .85, 1).t(-s * .42, s * .42, 0) + kugel(s * .20, voll_(je(voll=12, pc=5)), 'chitin', EIS2, .4).s_(1.1, .8, 1).t(s * .10, s * .36, 0)
    if v: m = m + sum((kugel(s * .035, 8, 'weiss', '#ffe0a0').t(s * .30, s * .42, z * s * .07) for z in (-1, 1)), M()) + platte(raute2d(s * .13, s * .20), s * .02, 0, 'lack', c2, .4, unten=False).r(-90, 90, 0).t(-s * .46, s * .70, 0)
    for e in (-1, 1):
        for i, w in enumerate((-52, -16, 20, 54)): r = np.radians(w); d = A_(np.sin(r), 0, e * np.cos(r)); l = s * (1.0 + .12 * (i in (0, 3))); m = m + rohr(np.array([d * s * .14 + [s * .06, s * .34, 0], d * l * .55 + [0, s * .62, 0], d * l + [0, .001, 0]]), lambda t: s * .042 * (1 - .6 * t) * je(voll=1, pc=1.4), voll_(je(voll=7, pc=3)), 'chitin', c, .3, zu=False)
    return m
def assel(s=.03):
    """Rollassel mit Panzerringen, vorn und hinten gleich; kriecht entlang x, steht auf y = 0."""
    k = je(voll=9, pc=5); P = [(0, -1)] + [(np.sqrt(max(0, 1 - q * q)) * (1 - .10 * (i % 2) * (S.art == 'voll')), q) for i, q in enumerate(np.linspace(-.93, .93, k))] + [(0, 1)]; m = dreh([(r * s * .48, q * s) for r, q in P], voll_(je(voll=16, pc=6)), 'chitin', '#8a86a0', .4, hart=60, laengs=False).r(0, 0, 90).s_(1, .75, 1).t(0, s * .16, 0)
    if S.art == 'voll': m = m + sum((rohr(np.array([(x * s, s * .15, e * s * .36), (x * s * 1.05, s * .12, e * s * .58), (x * s * 1.1, 0, e * s * .66)]), s * .03, 5, 'chitin', EIS2, zu=False) for x in np.linspace(-.6, .6, 6) for e in (-1, 1)), M())
    return m


def haken(r=.045, d=.011, c=STAHL):
    """Lasthaken, Aufhängung im Ursprung, hängt nach unten."""
    w = np.radians(np.linspace(90, -150, je(voll=22, pc=9, q=6, pcf=4, qf=4))); P = np.concatenate([[[0, 0, 0], [0, -r * .8, 0]], np.stack([np.cos(w) * r, -r * 2.0 + np.sin(w) * r, 0 * w], 1)[1:]]); return rohr(P, lambda t: d * (1.0 + .5 * np.sin(np.pi * np.clip(t * 1.1 - .1, 0, 1)) - .85 * np.clip(t * 5 - 4, 0, 1)), voll_(je(voll=10, pc=6, q=4, pcf=3, qf=3)), 'eisen', c, .5)


def raute3(b, h, mat='aqua', c=AQ2): return kristall(b, h, 4, mat, c, .5)
def nagel(L, r=.010, c='#5a5660'): return bolzen(L, r, c)
def tau(p, r_, r, w=5, rs=.014, seed=1):
    b = w * rs * 2.05
    if S.art == 'q': return achse(rund([(r + rs * 1.6, -b / 2), (r + rs * 1.6, b / 2)], (8, 8, 7), 'seil', SEILC, 0), p, r_)
    if fern(): return M()
    with grob(pc='q'): return achse(windung(r + rs * .6, -b / 2, b / 2, w if S.art == 'voll' else max(2, w // 2 + 1), rs if S.art == 'voll' else rs * 1.6, SEILC, seed=seed), p, r_)
def _wickel(r, y0, y1):
    with grob(pc='q'): return windung(r, y0, y1, 14 if S.art == 'voll' else 8, .019 if S.art == 'voll' else .036, SEILC)
def _kettchen(y0, y1, l, b, r, seed):
    with grob(pc='q'): return kette(y0, y1, *((l, b, r) if S.art == 'voll' else (l * 1.3, b * 1.2, r * 1.3)), EIS3, seed)
def keil(l, h, d, c=BLASS): return platte(np.array([[-l / 2, 0], [l / 2, 0], [l / 2, h], [-l / 2, h * .25]]), d, .003 if S.art == 'voll' else 0, 'eiche', c).t(0, 0, -d / 2)
def schwamm(a_, p, r_, n=4, s=.05, seed=1, c=('#a89070', '#d8c8a0')):
    """Baumschwämme an morschem Holz (halbe Teller)."""
    if S.art not in ('voll', 'pc'): return M()
    g = np.random.default_rng(seed); m = M(); w0 = np.degrees(np.arctan2(r_[0], r_[2]))
    for i in range(n if S.art == 'voll' else 2): q = s * g.uniform(.6, 1.2); m = m + rund([(0, -.25 * q), (q * .7, -.12 * q), (q, .05 * q), (q * .6, .24 * q), (0, .30 * q)], (16, 7, 5), 'pilz', c[1], 0, 60, True).t(0, 0, 0).r(8, 0, g.uniform(-8, 8)).t(p[0] + g.uniform(-.03, .03), p[1] + i * s * .75, p[2])
    return m


# ---------------------------------------------------------------- Türstöcke (Maß: frame in world3.js; Pfostenfuß bei ±(w/2 − 0.16), Kopf bei ±(w/2 − 0.40), Kappe Mitte y 2.99)
def _neu(a, w, form, seed):
    h = w / 2; g = np.random.default_rng(seed); y1 = 2.87; k = lambda y: h - .16 - .24 * y / 2.9
    for s in (-1, 1):
        p, q = (s * k(0), -.02, 0), (s * k(y1), y1, 0); ri = A_(q[0] - p[0], q[1] - p[1], 0); at = lambda y: (s * k(y), y, 0)
        if form == 2: a += stempel(p, q, .118, .112, HOLZ, seed + s, .008)
        else: a += kante(p, q, .20, .22, [HOLZ, HOLZ2][(s + form) // 2 % 2], f=.022, krumm=.006 * s)
        if form == 1:   # Kopfband mit Holznägeln, Keil unter der Kappe
            a += kante((s * (k(2.2) - .06), 2.15, 0), (s * (h - 1.02), 2.88, 0), .12, .13, BLASS, f=.012)
            if not fern(): a += sum((beschlag(at(y), ri, .20, .22, b) for y, b in ((.16, .13), (1.05, .05), (1.98, .055), (2.70, .10))), M())
            a += nagel([((s * (k(2.2) - .10 - .02 * i), 2.20 + .028 * i, z * .068), (0, 0, z)) for z in (-1, 1) for i in (0, 1)], .012, '#c89068')
        elif form == 2:
            a += stempel((s * (k(2.2) - .05), 2.14, .02), (s * (h - 1.02), 2.90, .02), .062, .056, BLASS, seed + 7 + s, .006, risse=1); a += quader(.30, .085, .24, 'eiche', .012, 0, HOLZ2).t(s * (k(y1) - .03), 2.855, 0)
            if not fern(): a += reif(at(.14), ri, .118, .10) + reif(at(1.52), ri, .118, .05) + reif(at(2.62), ri, .116, .06); a += tau(at(2.24), ri, .120, 6, .013, seed)
        else:   # Sattelholz und Laschen
            a += kante((s * (h - .12), 2.80, 0), (s * (h - 1.10), 2.80, 0), .14, .20, HOLZ3, f=.03) if not fern() else M()
            if not fern():
                a += sum((beschlag(at(y), ri, .20, .22, b) for y, b in ((.20, .16), (1.30, .05), (2.45, .055))), M())
                for z in (-1, 1): a += zug(.09, .46, .012, EIS2, ax=1).t(s * k(2.8), 2.80, z * .130); a += bolzen([((s * k(2.8), y, z * .136), (0, 0, z)) for y in (2.62, 2.76, 2.90, 3.0)], .017, MESSING, 'sechs')
                a += kante((s * (k(2.0) - .05), 1.98, 0), (s * (h - .86), 2.74, 0), .10, .12, BLASS, f=.012)
        if not fern():
            a += quader(.36, .06, .32, 'eiche', .010, 0, DUNKEL).t(s * k(0), .012, 0); kl = keil(.26, .055, .12).r(0, 0 if s < 0 else 180, 0); a += kl.t(s * (h - .26), 3.10, .02)
    c0 = HOLZ2 if form != 2 else HOLZ; xk = h - .08
    if form == 2: a += stempel((-xk, 2.99, 0), (xk, 2.985, 0), .128, .120, c0, seed + 20, .012)
    else: a += kante((-xk, 2.99, 0), (xk, 2.99, 0), .23, .24, c0, f=.024, krumm=-.010)
    if fern(): return
    X = (-h + .30, -h * .34, h * .34, h - .30); a += sum(((reif((x, 2.99, 0), (1, 0, 0), .127, .055) if form == 2 else beschlag((x, 2.99, 0), (1, 0, 0), .23, .24, .055)) for x in X), M())
    if form == 1 and S.art == 'voll':   # Beilhiebe und Zimmermannszeichen
        for i in range(9): x = g.uniform(-h + .5, h - .5); a += quader(.05, .006, .004, 'eiche', 0, 0, DUNKEL).r(0, 0, g.uniform(50, 80)).t(x, 2.99 + g.uniform(-.06, .06), .1205)
    if form == 3: a += tafel(.24, .20, .02).t(0, 2.99, .12) + tafel(.24, .20, .02).r(0, 180, 0).t(0, 2.99, -.12)
    if form == 2 and nah(): x = -h * .34 + .14; a += rohr(spline([(x, 2.88, .05), (x, 2.83, .05), (x + .02, 2.80, .05), (x + .035, 2.83, .05)], 3), .007, voll_(je(voll=8, pc=4, q=3)), 'eisen', EIS3, .5)
    if nah():   # lose Kette oder Seilschlinge pendelt an der Kappe
        x = [h * .5, h * .62, -h * .55][form - 1]
        if form == 2: P = np.array([(x + .055 * np.sin(t), 2.84 - .16 + .16 * np.cos(t), .06) for t in np.linspace(0, TAU, je(voll=40, pc=13, q=8))]); a.teil(seil(P, .011, SEILC, 5, True), (x, 2.86, .06), pendelt(5, 3, (0, 0, 1), ph=.2 * form))
        elif S.art != 'q': a.teil((_kettchen(2.88, 2.62, .062, .036, .0065, seed) + haken(.022, .006).t(0, 2.63, 0)).t(x, 0, .05), (x, 2.88, .05), pendelt(4, 3, (.3, 0, 1), ph=.2 * form))


def _alt(a, w, seed, sag):
    h = w / 2; g = np.random.default_rng(seed); sp = 1 if seed % 2 else -1; m = M(); K = dict(stoff='altholz', rc='#5a5048')
    m = m + stempel((-h + .16, -.02, 0), (-h + .40, 2.88, 0), .118, .108, ALTH, seed, .025, risse=4, rinde=.7, **K) + stempel((h - .16, -.02, 0), (h - .52, 2.88 - sag * .4, .02), .114, .106, ALTH2, seed + 1, -.02, risse=4, rinde=.8, **K)
    m = m + stempel((-h + .10, 2.98, 0), (.16, 2.98 - sag, 0), .126, .112, ALTH, seed + 2, .01, risse=3, splitter=(0, .30), **K) + stempel((-.10, 2.90 - sag, .01), (h - .18, 2.95 - sag * .4, 0), .112, .118, ALTH2, seed + 3, .01, risse=3, splitter=(.30, 0), **K)
    if not fern():
        m = m + stempel((-h + .28, 1.30, .06), (-h + 1.25, 2.84 - sag * .55, .06), .070, .062, HOLZ, seed + 4, .008, risse=1); kx = -.02
        m = m + reif((-h + .22, .72, 0), (.24, 2.9, 0), .116, .05, '#8a6a5c') + reif((h - .25, 1.75, 0), (-.3, 2.9, 0), .113, .05, '#8a6a5c') + reif((-h * .62, 2.955 - sag * .36, 0), (1, -.12, 0), .121, .05, '#8a6a5c')
        for z in (-1, 1): m = m + quader(.66, .13, .03, 'altholz', .006, 0, BLASS).r(0, 0, -6 + 9 * (z > 0)).t(kx + .02, 2.94 - sag, z * .130); m = m + nagel([((kx + dx, 2.94 - sag + dx * (.05 * z) + dy, z * .147), (0, 0, z)) for dx in (-.24, .24) for dy in (-.03, .03)], .011)
        m = m + tau((-h + .245, 1.06, 0), (.24, 2.9, 0), .116, 5, .013, seed); m = m + quader(.32, .05, .30, 'altholz', .008, 0, MORSCH).r(0, 8, 3).t(-h + .16, .01, 0) + quader(.30, .05, .28, 'altholz', .008, 0, MORSCH).r(0, -12, -4).t(h - .16, .01, 0)
        m = m + schwamm(None, (h - .30, .42, .075), (-.3, 0, 1), 5, .055, seed); m = m + keil(.24, .06, .12, ALTH).r(0, 0, 0).t(-h + .30, 3.08, 0)
        if S.art == 'voll': m = m + sum((stempel((-.05 + g.uniform(-.1, .1), 2.90 - sag, g.uniform(-.06, .06)), (.02 + g.uniform(-.16, .16), 2.74 - sag - g.uniform(0, .12), g.uniform(-.09, .09)), .010, .003, BLASS, seed + 40 + i, stoff='altholz', n=5, seg=3) for i in range(9)), M())
    a += m
    if nah():   # lose Faserstränge und ein Seilrest schwingen in der Bruchstelle
        x, y = .02, 2.86 - sag; P = [(x, y, .05), (x + .02, y - .12, .06), (x - .01, y - .26, .05), (x + .02, y - .36, .06)]; q = seil(spline(P, 4), .009, '#b8a078') + (sum((rohr(np.array([P[-1], (P[-1][0] + d, P[-1][1] - .06, P[-1][2] + e)]), .0025, voll_(4), 'seil', '#c8b088') for d, e in ((-.02, 0), (.0, .015), (.02, -.01))), M()) if S.art == 'voll' else M()); a.teil(q, P[0], pendelt(6, 2 + seed % 3, (.4, 0, 1), ph=seed % 7 / 7))


def _bruch(a, w, seed):
    h = w / 2; g = np.random.default_rng(seed); K = dict(stoff='altholz', rc='#5a5048'); s = 1 if seed % 2 else -1; m = M()
    m = m + stempel((-h + .16, -.02, 0), (-h + .34, 2.22, .10), .118, .110, ALTH, seed, .02, risse=4, rinde=.7, splitter=(0, .34), **K) + stempel((-h + .22, 2.42, -.02), (h * .40, .16, .50), .122, .112, ALTH2, seed + 1, .02, risse=4, splitter=(.36, .20), **K)
    m = m + stempel((h - .50, .11, -.60), (h - .20, .13, 1.45), .112, .104, ALTH, seed + 2, .012, risse=3, splitter=(.12, .30), **K) + stempel((h - .16, -.02, 0), (h - .22, .92, -.05), .118, .112, ALTH2, seed + 3, 0, risse=3, splitter=(0, .42), **K)
    if not fern():
        m = m + reif((-h + .20, .52, .02), (.18, 2.2, .1), .116, .055, '#8a6a5c') + reif((h - .18, .30, -.01), (-.06, .9, 0), .116, .055, '#8a6a5c'); m = m + tau((-h + .28, 1.62, .07), (.18, 2.2, .1), .114, 5, .013, seed)
        m = m + quader(1.10, .035, .19, 'altholz', .006, 0, ALTH2).r(4, 28, 9).t(-h * .28, .10, -.36) + quader(.72, .035, .17, 'altholz', .006, 0, MORSCH).r(-3, -40, -4).t(h * .25, .05, .72)
        for i in range(je(voll=16, pc=6, q=2)): w_ = g.uniform(0, TAU); l = g.uniform(.10, .30); x, z = g.uniform(-h * .6, h * .6), g.uniform(-.5, .8); m = m + stempel((x, .03, z), (x + np.cos(w_) * l, .035 + g.uniform(0, .05), z + np.sin(w_) * l), .016, .006, BLASS, seed + 50 + i, stoff='altholz', n=je(voll=6, pc=4, q=3), seg=2)
        for i in range(je(voll=8, pc=3, q=0)): m = m + brocken_(A_(1, .8, .9) * g.uniform(.04, .085), seed + 80 + i, 7, FELS2, stoff='stein').r(0, g.uniform(0, 360), 0).t(g.uniform(-h * .7, h * .5), .04, g.uniform(-.5, .7))
        m = m + schwamm(None, (-h + .24, .86, .13), (.2, 0, 1), 5, .055, seed)
    a += m
    if nah(): p = (-h + .33, 2.10, .19); a.teil(seil(spline([p, (p[0] + .03, p[1] - .18, p[2] + .02), (p[0] - .01, p[1] - .36, p[2]), (p[0] + .03, p[1] - .52, p[2] + .01)], 4), .009, '#b8a078'), p, pendelt(6, 3, (.5, 0, 1), ph=seed % 5 / 5))


for _n, _w, _f, _t in (('1', 3.2, 1, 'Kantholz mit Kopfbändern'), ('2', 3.2, 2, 'Rundholz mit Reifen und Seil'), ('3', 3.2, 3, 'Sattelholz, Laschen und Rautentafel'), ('B1', 4.0, 1, 'breit, Kantholz'), ('B2', 4.0, 3, 'breit, Sattelholz und Tafel')):
    modell(f'Tuerstock_{_n}', f'Türstock {_n}', 'Ausbau', 'frame neu', stufen=2, ao=.35, note=_t + '; Kette oder Seilschlinge pendelt')(lambda a, w=_w, f=_f, n=_n: _neu(a, w, f, 6100 + 10 * f + (n[0] == 'B') * 50))
for _n, _w, _q, _t in (('1', 3.2, .18, 6201), ('2', 3.2, .27, 6212), ('3', 3.2, .22, 6223), ('B1', 4.0, .24, 6234), ('B2', 4.0, .17, 6245)):
    modell(f'Tuerstock_Alt_{_n}' if _n[0] != 'B' else f'Tuerstock_Alt{_n}', f'Alter Türstock {_n}', 'Ausbau', 'frame alt', stufen=2, ao=.35, note='Kappe geknickt und mit Brettern geflickt, Hilfsstütze, Baumschwämme; Seilrest pendelt')(lambda a, w=_w, s=_t, q=_q: _alt(a, w, s, q))
for _n, _w, _t in (('_1', 3.2, 6301), ('_2', 3.2, 6312), ('B', 4.0, 6323), ('S', 2.4, 6334)):
    modell(f'Tuerstock_Bruch{_n}', f'Gebrochener Türstock {_n.strip("_")}', 'Ausbau', 'frame bruch', stufen=2, ao=.35, note='Zersplitterte Stempel, gestürzte Kappe, Späne und Schutt; Seilrest pendelt')(lambda a, w=_w, s=_t: _bruch(a, w, s))


@modell('Strecke', 'Prunkrahmen der Strecke', 'Ausbau', 'EL_Strecke', stufen=2, ao=.35, note='Rautentafel mit pulsierendem Kristall, Messingbänder')
def strecke(a):
    for s in (-1, 1):
        p, q = (s * 1.90, 0, 0), (s * 1.86, 2.90, 0); a += kante(p, q, .26, .28, HOLZ, f=.03); a += kante((s * 1.76, 2.16, 0), (s * 1.02, 2.90, 0), .16, .16, BLASS, f=.02, krumm=.0)
        if fern(): continue
        ri = A_(*q) - A_(*p); a += sum((beschlag((s * (1.90 - .04 * y / 2.9), y, 0), ri, .26, .28, b, c, .012) for y, b, c in ((.10, .17, EIS2), (.34, .05, MESSING), (1.98, .07, EIS), (2.74, .10, EIS))), M()); a += quader(.42, .05, .42, 'eisen', .008, 0, EIS2, g=.3).t(s * 1.90, .025, 0)
        for z in (-1, 1): a += tafel(.13, .20, .012, NAVY, MESSING, .042).r(0, 0 if z > 0 else 180, 0).t(s * 1.88, 1.30, z * .142)
        a += beschlag((s * 1.42, 2.50, 0), (-s * .74, .74, 0), .16, .16, .05); a += bolzen([((s * x, y, z * .083), (0, 0, z)) for x, y in ((1.70, 2.24), (1.08, 2.84)) for z in (-1, 1)], .020, MESSING, 'sechs')
    a += kante((-2.10, 3.035, 0), (2.10, 3.035, 0), .27, .30, HOLZ2, f=.034)
    if fern(): a += tafel(.44, .34, .06).t(0, 3.02, .13); return
    for x in (-2.03, -1.02, -.42, .42, 1.02, 2.03): a += beschlag((x, 3.035, 0), (1, 0, 0), .27, .30, .11 if abs(x) > 2 else .06, EIS if abs(x) > .5 else MESSING, .012)
    for s in (-1, 1): a += achse(rund([(0, 0), (.10, 0), (.085, .012), (0, .018)], (4, 4, 4), 'metall', MESSING, .9, 10), (s * 2.10, 3.035, 0), (s, 0, 0)) if nah() else M()
    for z, t in ((1, .10), (-1, .045)):
        a += tafel(.50, .30, t, '#2c3040', MESSING, .10).r(0, 0 if z > 0 else 180, 0).t(0, 3.035, z * .152)
    if nah(): p = (0, 3.035, .262); a.teil(raute3(.036, .115).s_(1, 1, .7).t(*p), p, pulst(.07, 4))


# ---------------------------------------------------------------- Verzug: Bohlen auf den Kappen
def _verzug(a, w, seed, alt=False):
    g = np.random.default_rng(seed); n = 7 if w > 3.5 else 6; X = np.linspace(-w / 2 + .34, w / 2 - .34, n); st, C = ('altholz', (ALTH, ALTH2, MORSCH)) if alt else ('eiche', (HOLZ, HOLZ2, HOLZ3, BLASS))
    for i, x in enumerate(X):
        if alt and i in (1, 4): continue
        L = 2.5 - (g.uniform(.3, .9) if alt and i == 3 else 0); b = g.uniform(.17, .25); y = 3.128 + g.uniform(-.006, .012); dz = g.uniform(-.04, .04) if L > 2.4 else (2.5 - L) / 2; ro, ki = g.uniform(-2.2, 2.2), g.uniform(-.8, .8) + (3.5 if alt and i == 2 else 0); k = kante((0, 0, -L / 2), (0, 0, L / 2), b, .042, C[i % len(C)], n=(0, 1, 0), f=.007, stoff=st, krumm=g.uniform(-.02, .02))
        if L < 2.4 and nah():   # abgebrochene Bohle mit Fasern
            for j in range(je(voll=11, pc=5, q=3)): q = (j + .5) / je(voll=11, pc=5, q=3) - .5; l = g.uniform(.06, .24); k = k + kante((q * b * .92, g.uniform(-.008, .008), -L / 2 + .02), (q * b * .92 + g.uniform(-.01, .01), g.uniform(-.03, .01), -L / 2 - l), b / 13 if S.art == 'voll' else b / 6, .022, BLASS, n=(0, 1, 0), f=.002, stoff='altholz')
        a += k.r(0, 0, g.uniform(-2, 2)).r(ki, ro, 0).t(x, y - (.05 if ki > 3 else 0), dz)
        if S.art == 'voll': a += nagel([((x + dx, y - .024, z), (0, -1, 0)) for z in (-1.12, 1.12) for dx in (-.04, .04)], .009)
    if fern(): return
    for z, c in ((-.42, C[1]), (.55, C[0])): a += stempel((-w / 2 + .20, 3.185, z), (w / 2 - .20, 3.18, z + g.uniform(-.1, .1)), .040, .034, c, seed + int(z * 10), .01, st, 1, n=je(voll=14, pc=6, q=4), seg=je(voll=30, pc=3, q=1))
    for i in range(je(voll=12, pc=4, q=0)): a += brocken_(A_(1, .7, .9) * g.uniform(.035, .075), seed + 30 + i, 7, [FELS2, KOHLE][i % 2], stoff=['stein', 'kohle'][i % 2]).r(0, g.uniform(0, 360), 0).t(g.uniform(-w / 2 + .3, w / 2 - .3), 3.20, g.uniform(-1.1, 1.1))
    if nah():   # Wurzelfasern hängen durch die Fugen
        x = X[2] + .5 * (X[3] - X[2]); z = g.uniform(-.5, .5); m = M()
        for i in range(je(voll=7, pc=3, q=2)): q = g.uniform(-.05, .05, 2); l = g.uniform(.10, .30); m = m + rohr(spline([(x + q[0], 3.13, z + q[1]), (x + q[0] * 1.4, 3.13 - l * .5, z + q[1] * .6), (x + q[0] * 2.0, 3.13 - l, z + q[1] * 1.6)], 3), lambda t: .005 * (1 - .8 * t) * je(voll=1, pc=1.4, q=2), voll_(je(voll=5, pc=3, q=3)), 'altholz', '#9a8468', zu=False)
        a.teil(m, (x, 3.13, z), pendelt(7, 3, (.6, 0, 1), ph=seed % 6 / 6))


for _n, _w, _a, _t in (('_1', 3.2, 0, 6401), ('_2', 3.2, 0, 6412), ('_B', 4.0, 0, 6423), ('_Alt', 3.2, 1, 6434), ('_AltB', 4.0, 1, 6445)):
    modell(f'Verzug{_n}', f'Verzug {_n.strip("_")}', 'Ausbau', 'planks', stufen=2, ao=.25, boden=False, note='Ungleiche Bohlen auf den Kappen, Querlatten, Steine darüber; Wurzelfasern schwanken')(lambda a, w=_w, s=_t, q=_a: _verzug(a, w, s, bool(q)))


# ---------------------------------------------------------------- Gleise
SPUR = .40
def schiene(P, c=EIS, hell=STAHL):
    """Schiene entlang P (Unterkante): Fuß, Steg und blank gefahrener Kopf."""
    P = np.asarray(P, float); m = M(); Q = np.array([(-.036, 0), (.036, 0), (.036, .010), (.012, .020), (.010, .046), (.022, .054), (.022, .070), (.016, .076), (-.016, .076), (-.022, .070), (-.022, .054), (-.010, .046), (-.012, .020), (-.036, .010)]) if S.art == 'voll' else np.array([(-.036, 0), (.036, 0), (.012, .022), (.022, .054), (.022, .076), (-.022, .076), (-.022, .054), (-.012, .022)]) if S.art == 'pc' else np.array([(-.026, 0), (.026, 0), (.022, .076), (-.022, .076)])
    m = rohr(P, 1, 4, 'eisen', c, .45, quer=Q, up=(0, 1, 0), runde=False, zu=S.art != 'qf'); o = m.N[:, 1] > .8; m.C[o] = m.C[o] / lin(c) * lin(hell); return m
def schwelle(z, seed, l=.525, alt=False, kipp=0.0, r=.062):
    g = np.random.default_rng(seed); st, c = ('altholz', [ALTH, ALTH2][seed % 2]) if alt else ('eiche', [HOLZ, HOLZ3, DUNKEL][seed % 3]); return kante((-l + g.uniform(0, .012), .036 + kipp, z + g.uniform(-.012, .012)), (l - g.uniform(0, .012), .036 - kipp, z + g.uniform(-.012, .012)), .13 + g.uniform(-.012, .012), .088, c, n=(0, 1, 0), f=.014, stoff=st)
def stuhl(x, z):
    """Schienenstuhl mit Schwellenschrauben."""
    if S.art == 'q': return quader(.13, .014, .085, 'eisen', 0, 0, EIS2).t(x, .084, z)
    m = zug(.14, .012, .09, EIS2, f=.003).t(x, .083, z); return m + bolzen([((x + s * .052, .089, z + t * .022 * s), (0, 1, 0)) for s in (-1, 1) for t in (1,)], .013, EIS, 'sechs') + (sum((zug(.022, .018, .05, EIS, f=.003).r(0, 0, s * -18).t(x + s * .036, .096, z) for s in (-1, 1)), M()) if S.art == 'voll' else M())


@modell('Gleis', 'Grubengleis', 'Gleise', 'EL_Gleis', stufen=2, ao=.18, note='Schienen mit Fuß, Steg und Kopf, Stühle, Schrauben, Laschen am Stoß; Stücke schließen bei z ±1.2 an')
def gleis(a):
    Z = (-.98, -.49, 0, .49, .98); g = np.random.default_rng(65)
    for i, z in enumerate(Z if not fern() else (-.9, -.3, .3, .9)): a += schwelle(z, 6500 + i)
    for s in (-1, 1): a += schiene([(s * SPUR, .080, -1.2), (s * SPUR, .080, 0), (s * SPUR, .080, 1.2)] if S.art == 'voll' else [(s * SPUR, .080, -1.2), (s * SPUR, .080, 1.2)])
    if fern(): return
    a += sum((stuhl(s * SPUR, z) for s in (-1, 1) for z in Z), M())
    if S.art != 'q':
        for s in (-1, 1):
            for e in (-1, 1): a += zug(.008, .032, .15, EIS2, f=.002).t(s * SPUR + .016, .115, e * 1.125) + zug(.008, .032, .15, EIS2, f=.002).t(s * SPUR - .016, .115, e * 1.125); a += bolzen([((s * SPUR + .020 * k, .115, e * (1.125 + d)), (k, 0, 0)) for k in (-1, 1) for d in (-.04, .04)], .009, EIS3, 'sechs')
    for i in range(je(voll=44, pc=38, q=0)):   # Schotterbett: nur in den Lücken zwischen den Schwellen, wo man es sieht
        z = (-.735, -.245, .245, .735)[i % 4] + g.uniform(-.125, .125); x = g.uniform(-.55, .55); h = g.uniform(.026, .046) * je(voll=1.2, pc=1.25)
        a += brocken_(A_(1, .72, .9) * h, 6540 + i, 3, [FELS2, KOHLE, FELS2, NAVY][(i // 4 + i) % 4], stoff=['stein', 'kohle', 'stein', 'stein'][(i // 4 + i) % 4]).r(0, g.uniform(0, 360), 0).t(x, h * .42, z)
    if S.art != 'q':   # Rollassel kriecht auf der Schwelle hin und her, lose Steinchen zittern
        a.teil(assel(.034).t(0, .081, -.49), (0, .081, .71), Motion('starr', osc=9, osc_c=1, axis=(0, 1, 0)))
        a.teil(sum((brocken_((r, r * .7, r * .9), 6590 + i, 6, [KOHLE, FELS2][i % 2], stoff=['kohle', 'stein'][i % 2]).t(x, .080 + r * .3, z) for i, (x, z, r) in enumerate(((.13, .02, .022), (.21, -.02, .016), (-.16, .505, .019)))), M()), (.05, .08, .2), Motion('starr', bob=.0035, bob_c=18, osc=.5, osc_c=11, axis=(0, 1, 0)))


@modell('Gleis_Bruch', 'Abgerissenes Gleis', 'Gleise', 'EL_Gleis_Bruch', stufen=2, ao=.2, boden=False, note='Schienen hängen verbogen in die Grube, Schwellen gesplittert; die letzte Schwelle schaukelt an der Schraube')
def gleis_bruch(a):
    for i, z in enumerate((.98, .49, .02)): a += schwelle(z, 6560 + i, alt=i == 2)
    B1 = [(-SPUR, .080, 1.2), (-SPUR, .080, .3), (-SPUR, .079, -.25), (-SPUR - .01, .04, -.62), (-SPUR - .05, -.14, -.92), (-SPUR - .10, -.42, -1.08), (-SPUR - .115, -.735, -1.12)]; B2 = [(SPUR, .080, 1.2), (SPUR, .080, .2), (SPUR, .080, -.30), (SPUR + .02, .072, -.66), (SPUR + .06, .02, -.93), (SPUR + .115, -.10, -1.14)]
    a += schiene(spline(B1, 6), '#a89a98'); a += schiene(spline(B2, 6), '#a89a98')
    if fern(): return
    a += sum((stuhl(s * SPUR, z) for s in (-1, 1) for z in (.98, .49, .02)), M()); g = np.random.default_rng(66)
    a += stempel((-.52, .02, -.44), (.10, -.03, -.52), .060, .055, ALTH, 6570, splitter=(0, .26), stoff='altholz'); p = (SPUR + .03, .07, -.76); k = stempel((SPUR + .06, .02, -.78), (SPUR - .46, -.30, -.70), .056, .050, ALTH2, 6571, splitter=(0, .22), stoff='altholz'); a.teil(k, p, pendelt(3.0, 2, (0, 0, 1)))
    for i in range(je(voll=24, pc=20, q=0)): h = g.uniform(.026, .048) * je(voll=1.2, pc=1.25); a += brocken_(A_(1, .72, .9) * h, 6580 + i, 3, [FELS2, KOHLE, FELS2][i % 3], stoff=['stein', 'kohle', 'stein'][i % 3]).r(0, g.uniform(0, 360), 0).t(g.uniform(-.54, .54), h * .42, (.735, .255, 1.12)[i % 3] + g.uniform(-.11, .10))


@modell('Drehplatte', 'Drehscheibe', 'Gleise', 'EL_Drehplatte', stufen=2, ao=.2, note='Riffelblech mit gekreuzten Schienen, Messingrand, Rautennabe')
def drehplatte(a):
    n = (72, 28, 14); a += rund([(.90, 0), (.952, 0), (.952, .060), (.935, .085), (.885, .085), (.880, .055)], n, 'eisen', EIS2, .35, 30); a += rund([(.872, .050), (.872, .092), (0, .092)], n, 'eisen', EIS, .35, 20)
    if fern(): a += rund([(.90, .086), (.84, .097)], n, 'metall', MESSING, .9); a += sum((quader(.05, .05, 1.68, 'eisen', 0, 2, STAHL, g=.5).t(s * SPUR, .118, 0) for s in (-1, 1)), M()); return
    a += rund([(.868, .092), (.860, .108), (.822, .108), (.815, .092)], n, 'metall', MESSING, .9); a += bolzen([((x, .108, z), (0, 1, 0)) for x, z in kranzpunkte(16, .841, .2)], .016, EIS2, 'sechs')
    a += bolzen([((x, .085, z), (0, 1, 0)) for x, z in kranzpunkte(20, .910)], .014, EIS3)
    def gekuerzt(x): return np.sqrt(.81 ** 2 - x * x)
    for s in (-1, 1): L = gekuerzt(SPUR + .03); a += schiene([(s * SPUR, .091, -L), (s * SPUR, .091, L)])
    for s in (-1, 1):
        for k in (-1, 1): L = gekuerzt(SPUR + .03); a += schiene([(k * (SPUR + .055), .091, s * SPUR), (k * L, .091, s * SPUR)])
        a += schiene([(-SPUR + .055, .091, s * SPUR), (SPUR - .055, .091, s * SPUR)])
    if S.art == 'voll':   # Riffelblech
        for i in range(-13, 14):
            for j in range(-13, 14):
                x, z = i * .058, j * .058
                if .17 < np.hypot(x, z) < .78 and min(abs(abs(x) - SPUR), abs(abs(z) - SPUR)) > .058: a += quader(.034, .005, .010, 'eisen', 0, 0, EIS3, g=.5).r(0, 45 if (i + j) % 2 else -45, 0).t(x, .0935, z)
    a += rund([(.155, .092), (.155, .112), (.135, .124), (.05, .130), (0, .130)], (36, 16, 8), 'metall', MESSING, .9); a += rund([(.085, .126), (.075, .148), (0, .158)], (4, 4, 4), 'lack', '#ff7a34', .2, 8) if S.art == 'q' else M(); a += bolzen([((x, .122, z), (0, 1, 0)) for x, z in kranzpunkte(8, .118)], .012, EIS2)
    for w in (45, 225): a += (zug(.17, .022, .07, ROT, 'lack', .3).t(.70, .105, 0) + (welle((.70, .112, 0), (.70, .160, 0), .016) if S.art != 'q' else M())).r(0, w, 0)
    _ganz(a, Motion('starr', osc=.6, osc_c=1, axis=(0, 1, 0)))   # die Scheibe arbeitet im Lager
    if S.art != 'q': p = (0, .128, 0); a += rund([(.112, .131), (.104, .137), (0, .137)], (36, 12, 8), 'eisen', NAVY, .5); a.teil(rund([(.088, 0), (.080, .022), (0, .034)], (4, 4, 4), 'weiss', '#ff6a28', 0, 8).stoff('gluehen').t(*p), p, pulst(.06, 3))


@modell('Druckplatte', 'Druckplatte', 'Gleise', 'EL_Druckplatte', stufen=2, ao=.15, note='Achteckige Trittplatte mit Rautenrand; Warnpfeile glühen, die Platte zittert auf der Feder')
def druckplatte(a):
    f = 8 / max(S.q, 1e-6); R = lambda P, st='eisen', c=EIS2, g=.35: dreh(P, f, st, c, g, hart=10, laengs=False); a += R([(.78, 0), (.867 * 1.0, 0), (.867, .045), (.835, .066), (.775, .066), (.770, .030)])
    if fern(): a += R([(.765, .070), (0, .070)], c=NAVY); a += R([(.76, .071), (.70, .078)], 'metall', MESSING); return
    P = R([(.760, .030), (.760, .070), (.745, .078), (0, .078)], c=EIS) + R([(.735, .077), (.725, .090), (.655, .090), (.645, .077)], 'metall', MESSING, .9)
    if S.art == 'voll': P = P + R([(.50, .077), (.495, .083), (.470, .083), (.465, .077)], 'metall', MESSING, .9)
    P = P + bolzen([((x, .090, z), (0, 1, 0)) for x, z in kranzpunkte(8, .700)], .020, EIS2, 'sechs'); glut = M()
    for k in range(4):
        w = k * 90 + 45; pf = np.array([[-.10, 0], [0, .085], [.10, 0], [.10, .045], [0, .135], [-.10, .045]])
        P = P + platte(pf * 1.28 - [0, .012], .008, .002 if S.art == 'voll' else 0, 'eisen', EIS2, .4, unten=False).r(-90, 0, 0).t(0, .077, -.24).r(0, w, 0); glut = glut + platte(pf, .013, 0, 'weiss', '#ff6a30', 0, unten=False).r(-90, 0, 0).t(0, .078, -.24).r(0, w, 0)
    if S.art == 'voll': P = P + sum((quader(.05, .005, .012, 'eisen', 0, 0, EIS3, g=.4).r(0, 45 * (i % 2) * 2 - 45, 0).t(np.cos(i * 2.4) * (.10 + .0045 * i), .079, np.sin(i * 2.4) * (.10 + .0045 * i)) for i in range(118) if min(abs((np.degrees(i * 2.4) + 45) % 90 - 45), 99) > 18 or i > 80), M())
    P = P + rund([(.115, .077), (.115, .092), (.09, .100), (0, .100)], (28, 12, 8), 'metall', MESSING, .9) + rund([(.065, .098), (0, .112)], (4, 4, 4), 'weiss', '#ff5a28', 0, 5).stoff('gluehen'); mo = Motion('starr', bob=.003, bob_c=18); a.teil((P + glut.stoff('gluehen')).s_(1, .84, 1), (0, .067, 0), mo, name='EH_Druckplatte_Platte')
    for x, z in kranzpunkte(4, .812, 0): a += achse(rund([(0, 0), (.022, 0), (.022, .012), (0, .02)], (12, 6, 5), 'metall', STAHL, .8), (x, .064, z), (0, 1, 0)) if S.art != 'q' else M()


@modell('Prellbock', 'Prellbock', 'Gleise', 'EL_Prellbock', ao=.35, note='Rot-weißer Balken mit gefederten Tellern, die nachschwingen')
def prellbock(a):
    for s in (-1, 1):
        a += kante((s * .43, 0, .05), (s * .43, .978, .05), .17, .17, HOLZ, f=.022); a += kante((s * .43, .015, .86), (s * .43, .86, .10), .13, .15, HOLZ3, n=(1, 0, 0), f=.018); a += quader(.24, .07, .96, 'eiche', .012, 2, DUNKEL).t(s * .43, .035, .43)
        if not fern():
            a += sum((beschlag((s * .43, y, .05), (0, 1, 0), .17, .17, b, EIS) for y, b in ((.14, .07), (.93, .06))), M()); a += beschlag((s * .43, .44, .48), (0, .845, -.76), .15, .13, .05, n=(1, 0, 0)); a += keil(.20, .09, .10, BLASS).r(0, 90, 0).t(s * .43, .07, .74)
            a += zug(.19, .23, .014, EIS2).t(s * .43, .66, -.128); a += bolzen([((s * .43 + x, .66 + y, -.135), (0, 0, -1)) for x in (-.065, .065) for y in (-.085, .085)], .016, MESSING, 'sechs')
            a += achse(rund([(0, 0), (.068, 0), (.068, .02), (.045, .03), (.045, .055), (0, .055)], (24, 10, 7), 'eisen', EIS), (s * .43, .66, -.120), (0, 0, -1))
            k = je(voll=54, pc=20, q=0); t = np.linspace(0, 1, k + 1); F = rohr(np.stack([np.cos(t * TAU * 3) * .036, np.sin(t * TAU * 3) * .036, -.148 - t * .034], 1) + [s * .43, .66, 0], .007, voll_(je(voll=8, pc=4)), 'eisen', EIS3, .5) if k else M()
            p = (s * .43, .66, -.18); a.teil(F + achse(rund([(0, 0), (.082, 0), (.088, .008), (.080, .018), (0, .023)], (30, 12, 8), 'eisen', EIS2, .5, 40), p, (0, 0, -1)), p, Motion('starr', smin=.985, smax=1.015, s_c=6, ph=.25 * (s > 0)))
    a += quader(1.31, .24, .085, 'lack', .012, 0, ROT, g=.2).t(0, .66, -.078); n = 5
    if not fern():
        for i in range(n): x = -.50 + 1.0 * i / (n - 1); P = np.array([[x - .085, -.121], [x - .015, -.121], [x + .085, .121], [x + .015, .121]]); a += platte(P, .004, 0, 'lack', '#fff0d0', 0, unten=False).r(0, 180, 0).sx().t(0, .66, -.1205) if abs(abs(x) - .43) > .11 or True else M()
        a += beschlag((-.62, .66, -.078), (1, 0, 0), .24, .085, .05) + beschlag((.62, .66, -.078), (1, 0, 0), .24, .085, .05)
    a += kante((-.43, .22, .05), (.43, .22, .05), .12, .10, HOLZ2, f=.012)
    if nah():
        a += laterne_fest(a, (0, .785, -.05), .12)


def laterne_fest(a, p, h, mat='licht', c='#ffd890'):
    """Kleine Signallaterne: Sockel, Scheibe, Haube; die Scheibe flackert."""
    x, y, z = p; r = h * .34; a.teil(rund([(r * .72, h * .20), (r * .86, h * .42), (r * .72, h * .66)], (20, 9, 6), 'weiss', c, 0, 60).stoff(mat).t(x, y, z), (x, y + h * .4, z), flackert(.03, 17)); m = rund([(0, 0), (r * 1.1, 0), (r * 1.1, h * .10), (r * .8, h * .20), (0, h * .20)], (22, 10, 6), 'metall', MESSING, .9) + rund([(r * .8, h * .66), (r * 1.15, h * .68), (r * .55, h * .88), (r * .22, h * .92), (0, h * 1.0)], (22, 10, 6), 'lack', PETROL, .2)
    if S.art != 'q': m = m + sum((welle((np.cos(w) * r * .92, h * .18, np.sin(w) * r * .92), (np.cos(w) * r * .92, h * .68, np.sin(w) * r * .92), r * .07, EIS2, (8, 4, 3)) for w in np.arange(4) * TAU / 4 + .4), M())
    return m.t(x, y, z)


# ---------------------------------------------------------------- Loren und Karren
def kasten(a, u, o, y0, y1, bretter, d=.035, c=(HOLZ, HOLZ3, HOLZ2), rahmen=EIS2):
    """Trichterkasten aus Brettern: u, o = halbe Breite (x, z) unten und oben; innen hohl."""
    H = y1 - y0; lx, lz = np.hypot(o[0] - u[0], H), np.hypot(o[1] - u[1], H); n = bretter if not fern() and S.art != 'q' else 1 if fern() else 2
    for s in (-1, 1):
        nx = norm(A_(s * H, -(o[0] - u[0]), 0)); nz = norm(A_(0, -(o[1] - u[1]), s * H))
        for i in range(n):
            t = (i + .5) / n; y = y0 + H * t; x, z = u[0] + (o[0] - u[0]) * t, u[1] + (o[1] - u[1]) * t; g = .004 * (S.art == 'voll')
            a += kante((s * x, y, -z), (s * x, y, z), lx / n - g, d, c[(i + (s > 0)) % len(c)], n=nx, f=.007); a += kante((-x + d * .5, y, s * z), (x - d * .5, y, s * z), lz / n - g, d, c[(i + 1 + (s > 0)) % len(c)], n=nz, f=.007)
    a += quader(2 * u[0], .03, 2 * u[1], 'eiche', 0, 2, DUNKEL).t(0, y0 + .02, 0)
    b = .055
    for s in (-1, 1): a += zug(b, .05, 2 * o[1] + b, rahmen).t(s * o[0], y1 - .025, 0) + zug(2 * o[0] - b, .05, b, rahmen, ax=0).t(0, y1 - .025, s * o[1])
    if fern(): return
    for sx in (-1, 1):
        for sz in (-1, 1):
            p, q = A_(sx * (u[0] + .012), y0 - .02, sz * (u[1] + .012)), A_(sx * (o[0] + .012), y1 - .02, sz * (o[1] + .012)); e = norm(q - p)
            for nn, w in ((norm(A_(sx * H, -(o[0] - u[0]), 0)), A_(0, 0, -sz)), (norm(A_(0, -(o[1] - u[1]), sz * H)), A_(-sx, 0, 0))):
                v = w * .035 + nn * .010; a += kante(p + v, q + v, .072, .010, EIS, n=nn, f=.002, stoff='eisen'); a += bolzen([(p + (q - p) * t + v + nn * .005, nn) for t in (.14, .38, .62, .84)], .012, MESSING)


@modell('Lore', 'Lore', 'Gleise', 'EL_Lore', ao=.35, note='Nase −Z mit Lampe bei (0, 0.716, −0.87); Räder als eigene Teile (Achse x), Kupplungskette pendelt')
def lore(a):
    kasten(a, (.315, .60), (.485, .775), .40, 1.03, 4)
    for s in (-1, 1): a += kante((s * .25, .325, -.79), (s * .25, .325, .79), .12, .10, DUNKEL, n=(1, 0, 0), f=.012)
    for z in (-.74, 0, .74) if nah() else (): a += kante((-.33, .325, z), (.33, .325, z), .10, .10, HOLZ3, n=(0, 1, 0), f=.012)
    for i, (x, z) in enumerate(((.40, -.42), (-.40, -.42), (.40, .42), (-.40, .42))):
        s = np.sign(x); a.teil(rad_(.165, .080, 6, c=EIS, spur=.190).r(0, 180 if s > 0 else 0, 0).t(x, .165, z), (x, .165, z), Motion('starr', axis=(1, 0, 0)), name=f'EH_Lore_Rad{i}')
        if nah():   # Achslager mit Blattfeder
            a += zug(.055, .17, .12, EIS2).t(s * .325, .235, z); a += bolzen([((s * .354, .20 + .08 * k, z + .035 * e), (s, 0, 0)) for k in (0, 1) for e in (-1, 1)], .011, MESSING)
            if S.art == 'voll':
                for j in range(4): l = .17 - .035 * j; a += rohr([(s * .325, .322 - .012 * j + .030 * (t / l) ** 2, z + t) for t in np.linspace(-l, l, 13)], 1, 4, 'eisen', EIS3, .5, quer=np.array([(-.022, -.005), (.022, -.005), (.022, .005), (-.022, .005)]), runde=False)
    for z in (-.42, .42) if nah() else (): a += welle((-.46, .165, z), (.46, .165, z), .026, EIS2, (14, 7, 5), 'eisen', .5)
    w = np.degrees(np.arctan2(.17, .63)); wz = np.degrees(np.arctan2(.175, .63))
    for s in (-1, 1): a += tafel(.23, .23, .018, '#2c3040', MESSING, .075).r(w, 0, 0).r(0, 90 * s, 0).t(s * .425, .735, 0) if not fern() else M(); a += (raute3(.028, .080, 'glanz', '#ffd070').s_(1, 1, .5).r(w, 0, 0).r(0, 90 * s, 0).t(s * .446, .735, 0) if nah() else M())
    # Stirnlampe
    a += achse(rund([(0, -.02), (.070, -.02), (.098, .05), (.104, .095), (.092, .100), (.088, .080)], (32, 14, 8), 'metall', MESSING, .9), (0, .716, -.735), (0, 0, -1)); p = (0, .716, -.822); L = achse(rund([(.090, 0), (.070, .010), (0, .016)], (28, 12, 8), 'weiss', '#fff0c8', 0, 80), p, (0, 0, -1)).stoff('licht'); a.licht.append((0, .716, -.87))
    if nah(): a.teil(L, p, flackert(.02, 15)); a += zug(.13, .10, .10, NAVY).t(0, .60, -.735); a += achse(rund([(.106, .0), (.118, .0), (.118, .05), (.106, .05)], (28, 12, 8), 'eisen', EIS2), (0, .716, -.785), (0, 0, -1)); a += sum((welle((np.cos(w_) * .098, .716 + np.sin(w_) * .098, -.836), (-np.cos(w_) * .098, .716 - np.sin(w_) * .098, -.836), .0045, EIS2, (6, 4, 3)) for w_ in (np.pi / 4, 3 * np.pi / 4)), M()) if S.art != 'q' else M()
    else: a += L
    for s in (-1, 1) if nah() else (-1,): a += quader(.20, .15, .06, 'eisen', .012, 0, EIS, g=.5).t(0, .315, s * .808)
    if nah():
        a += bolzen([((x, .315 + y, s * .838), (0, 0, s)) for s in (-1, 1) for x in (-.075, .075) for y in (-.05, .05)], .012, MESSING); q = (0, .285, .80); K = kette(.26, .06, .062, .040, .0085, EIS3, 5) if S.art != 'q' else _kettchen(.26, .08, .11, .05, .012, 5); a.teil(K.t(0, 0, .80), (0, .26, .80), pendelt(6, 4, (1, 0, .3)))
        a += kante((.51, .30, .30), (.545 - .02, .80, .52), .03, .016, EIS, n=(1, 0, 0), f=.003, stoff='eisen') if S.art != 'q' else M(); a += welle((.525, .78, .515), (.525, .92, .575), .019, ROT, (12, 6, 4), 'lack', .2) if S.art != 'q' else M()


@modell('Lore_Ladung', 'Kohleladung', 'Gleise', 'EL_Lore_Ladung', ao=.2, stufen=2, boden=False, note='Kohle in einzelnen Brocken mit etwas Golderz')
def lore_ladung(a):
    a += kohle(je(voll=82, pc=62, q=4, pcf=0, qf=0), .29, .53, .38, (.045, .085), 67).t(.02, .875, 0); g = np.random.default_rng(67)
    for i in range(je(voll=7, pc=4, q=2, pcf=0, qf=0)): w, d = i * 2.4, .25 + .05 * i; s = g.uniform(.026, .04); s = s * je(voll=1.1, pc=1.5, q=1.3, pcf=1, qf=1); p = (.02 + np.cos(w) * d * .31, .885 + .38 * (1 - d) ** .85 + je(voll=.02, pc=.045, q=0, pcf=0, qf=0), np.sin(w) * d * .56); a += brocken_((s, s * .8, s), 6790 + i, 6, '#ffc84a', stoff='metall', hell=.3).t(*p) if i % 2 or S.art == 'q' else M(); glimmer(a, [(p, s)] if i % 2 == 0 and S.art != 'q' else [], 6780 + i)


@modell('Schubkarre', 'Schubkarre', 'Gleise', 'EL_Schubkarre', stufen=2, ao=.3, note='Rad als eigenes Teil (Achse x), Erz und Kohle geladen; Griffe +Z')
def schubkarre(a):
    kasten(a, (.225, .27), (.360, .40), .37, .690, 3, .028)
    for s in (-1, 1):
        P = [(s * .115, .195, -.56), (s * .20, .30, -.20), (s * .265, .375, .30), (s * .30, .43, .62), (s * .30, .44, .85)]
        a += rohr(spline(P, je(voll=6, pc=2, q=1)), lambda t: .031 - .006 * t, voll_(je(voll=14, pc=7, q=4, pcf=3, qf=3)), 'eiche', HOLZ3); a += kante((s * .27, .40, .22), (s * .30, 0, .30), .055, .05, HOLZ, f=.008)
        if not fern(): a += reif((s * .30, .435, .68), (0, .02, 1), .0265, .03, EIS); a += beschlag((s * .297, .05, .29), (.03 * s, -.4, .08), .055, .05, .05, EIS2)
        if S.art == 'voll': a += tau((s * .30, .438, .79), (0, .01, .1), .025, 8, .006, 3)
    a += kante((-.28, .20, .26), (.28, .20, .26), .045, .035, HOLZ2, f=.006) if not fern() else M()
    p = (0, .195, -.50); R = rad_(.196, .060, 6, c=EIS2, nabe=.24)
    if nah(): a.teil(R.t(*p), p, Motion('starr', axis=(1, 0, 0)), name='EH_Schubkarre_Rad'); a += welle((-.15, .195, -.50), (.15, .195, -.50), .017, EIS3, (12, 6, 4)); a += bolzen([((s * .152, .195, -.50), (s, 0, 0)) for s in (-1, 1)], .024, MESSING, 'sechs')
    else: a += R.t(*p)
    a += kohle(je(voll=34, pc=24, q=3, pcf=0, qf=0), .24, .28, .070, (.030, .046), 68).t(0, .610, 0); g = np.random.default_rng(68)
    for i in range(je(voll=7, pc=4, q=1, pcf=0, qf=0)): w = i * 2.4; s = g.uniform(.026, .038); p = (np.cos(w) * .12, .672, np.sin(w) * .15); a += brocken_((s, s * .8, s), 6890 + i, 6, '#ffc84a' if i % 2 else '#e8e0e4', stoff='metall' if i % 2 else 'erz').t(*p) if i % 2 == 0 or S.art == 'q' else M(); glimmer(a, [(p, s)] if i % 2 and S.art != 'q' else [], 6880 + i)


# ---------------------------------------------------------------- Dampfwinde
@modell('Dampfwinde', 'Dampfwinde', 'Maschinen', 'EL_Dampfwinde', ao=.35, note='Kreuzschleifen-Dampfmaschine: Kolbenstange, Schwungrad, Ritzel und Zahnrad laufen im richtigen Verhältnis 3:1; Trommel, Seilscheibe, Fliehkraftregler, Zeiger, Rauch, Haken')
def dampfwinde(a):
    X, Y1, Y2, HUB, T1 = .25, .98, .58, .14, 6; F_ = nah()
    # Grundrahmen
    for z in (-.55, .55): a += kante((-1.32, .08, z), (1.25, .08, z), .16, .15, HOLZ3, f=.018)
    for x in (-1.24, -.55, .25, 1.12): a += kante((x, .075, -.62), (x, .075, .62), .15, .13, DUNKEL, n=(0, 1, 0), f=.014)
    a += zug(2.50, .022, 1.02, EIS2).t(-.035, .160, 0); a += bolzen([((x, .171, z), (0, 1, 0)) for x in np.linspace(-1.22, 1.15, je(voll=17, pc=5, q=2)) for z in (-.48, .48)], .014, EIS3)
    a += bolzen([((x, .08, s * .626), (0, 0, s)) for x in (-1.24, -.55, .25, 1.12) for s in (-1, 1)], .022, MESSING, 'sechs')
    # Kessel: Feuerbüchse, Schüsse mit Nietreihen, Dom, Schornstein
    B = (-.92, 0); a += (rund([(.345, .17), (.365, .20), (.365, .50), (.345, .53)], (44, 18, 10), 'eisen', EIS2, .3) + rund([(.330, .52), (.330, 1.38)], (44, 18, 10), 'lack', PETROL, .2, laengs=False) + rund(spline([(.330, 1.38), (.300, 1.48), (.20, 1.56), (.085, 1.60), (0, 1.60)], 3), (44, 18, 10), 'lack', PETROL2, .3, 60)).t(B[0], 0, B[1])
    for y in (.535, .94, 1.38): a += bauchreif(.330, .016, .044, y, (44, 18, 10)).t(B[0], 0, 0); a += bolzen([((B[0] + x, y, z), (x, 0, z)) for x, z in kranzpunkte(je(voll=28, pc=8, q=4), .343)], .010, EIS3 if y > 1 else MESSING) if S.art != 'q' else M()
    if S.art == 'voll': a += sum((bolzen([((B[0] + np.cos(w) * .331, y, np.sin(w) * .331), (np.cos(w), 0, np.sin(w))) for y in np.linspace(.60, 1.32, 14)], .008, PETROL2) for w in (.4, 2.2, 4.4)), M())
    C = (-1.03, -.10); a += (rund([(.085, 1.48), (.085, 1.92), (.115, 1.95), (.120, 2.02), (.104, 2.045), (.080, 2.045), (.075, 1.90), (0, 1.90)], (28, 11, 6), 'eisen', EIS2, .35) + (rund([(.084, 1.66), (.096, 1.66), (.096, 1.71), (.084, 1.71)], (28, 11, 6), 'metall', MESSING, .9) if S.art != 'q' else M()) + rund([(.115, 1.965), (.128, 1.985), (.115, 2.005)], (28, 11, 6), 'metall', MESSING, .9)).t(C[0], 0, C[1]); dampf(a, (C[0], 1.98, C[1]), .55, .065, 4, 5, '#8a8494', 3)
    # Feuertür mit Glut
    a += zug(.27, .23, .03, EIS).t(B[0], .35, .352); a += (sum((quader(.18, .020, .012, 'weiss', 0, 0, '#ff8a30').stoff('gluehen').t(B[0], .30 + .036 * i, .370) for i in range(je(voll=4, pc=4, q=2))), M()) if F_ else M()); a += zug(.022, .17, .03, EIS2).t(B[0] + .115, .35, .372) + zug(.022, .17, .03, EIS2).t(B[0] - .115, .35, .372); a.licht.append((B[0], .35, .45)); a += bolzen([((B[0] + x, .35 + y, .367), (0, 0, 1)) for x in (-.115, .115) for y in (-.095, .095)], .013, MESSING); a += haufen(18, .15, .10, .08, (.022, .036), 71).t(B[0] + .02, .172, .47) if S.art == 'voll' else sum((brocken_((.034, .028, .031), 710 + i, 6).t(B[0] - .06 + .075 * i, .195, .46 + .03 * (i % 2)) for i in range(2)), M()) if S.art == 'pc' else M()
    if F_: uhr(a, (B[0] + .02, 1.16, .350), .085, 0, 25, 0, 1); uhr(a, (B[0] + .23, .76, .262), .055, 40, 60, 0, 2) if S.art != 'q' else None
    # Wasserstandsglas
    if F_: x, z = B[0] - .20, .285; a += welle((x, .66, z), (x, .90, z), .013, AQ, (10, 6, 4)).stoff('aqua'); a += sum((achse(rund([(0, -.02), (.024, -.02), (.024, .02), (0, .02)], (14, 7, 5), 'metall', MESSING, .9), (x, y, z), (0, 1, 0)) + welle((x, y, z - .05), (x, y, z), .012, MESSING, (8, 5, 3)) for y in (.65, .91)), M())
    # Sicherheitsventil bläst ab
    a += (rund([(.04, 0), (.04, .07), (.028, .08), (.028, .12), (.045, .125), (.04, .15), (0, .16)], (18, 9, 6), 'metall', MESSING, .9)).t(-.80, 1.52, .06) if F_ else M(); a += (welle((-.80, 1.665, .06), (-.60, 1.65, .06), .009, EIS3, (8, 4, 3)) + kugel(.030, 12, 'eisen', EIS2, .4).t(-.60, 1.635, .06)) if S.art in ('voll', 'pc') else M(); dampf(a, (-.80, 1.68, .06), .30, .030, 3, 8, seed=4)
    # Lagerböcke
    for z in (-.44, .29):
        V = np.array([[-.42, .171], [-.30, .171], [-.12, .44], [.12, .44], [.30, .171], [.42, .171], [.155, 1.03], [.10, 1.08], [-.10, 1.08], [-.155, 1.03]]); a += platte(V, .06, .010 if S.art == 'voll' else 0, 'lack', PETROL, .2).t(X, 0, z - .03)
        if S.art in ('voll', 'pc'): a += sum((achse(rund([(0, -.055), (.062, -.055), (.062, .055), (0, .055)], (22, 10, 7), 'metall', MESSING, .9), (X, y, z), (0, 0, 1)) for y in (Y1, Y2)), M()); a += bolzen([((X + x, y, z + e * .032), (0, 0, e)) for x, y in ((-.34, .20), (.34, .20), (-.13, .50), (.13, .50), (-.085, .80), (.085, .80)) for e in (-1, 1)], .014, EIS3, 'sechs'); a += sum((welle((X, Y1 + .05, z), (X, Y1 + .13, z), .014, MESSING, (10, 6, 4)) for _ in (0,)), M())
    # Trommel mit Seil, großes Zahnrad
    Z0, Z1 = -.385, .235; D = achse(rund([(0, Z0), (.200, Z0), (.200, Z1), (0, Z1)], (36, 16, 9), 'eiche', HOLZ3, 0), (0, 0, 0), (0, 0, 1))
    for z in (Z0, Z1): D = D + achse(rund([(0, -.018), (.325, -.018), (.335, 0), (.325, .018), (0, .018)], (48, 16, 8), 'eiche', HOLZ, 0, 40), (0, 0, z), (0, 0, 1)) + (reif((0, 0, z), (0, 0, 1), .330, .040, EIS, .010, (48, 16, 8)) if S.art != 'q' else M()); D = D + bolzen([((x, y, z + e * .018), (0, 0, e)) for x, y in kranzpunkte(8, .28) for e in (-1, 1)], .016, MESSING, 'sechs')
    if F_: D = D + sum((quader(.08, .012, .012, 'eiche', 0, 0, DUNKEL).t(0, 0, 0) for _ in ()), M()) + (_wickel(.216, Z0 + .035, Z1 - .035).r(90, 0, 0) if S.art != 'q' else achse(rund([(.236, Z0 + .02), (.236, Z1 - .02)], (9, 9, 9), 'seil', SEILC, 0), (0, 0, 0), (0, 0, 1)))
    D = D + zahnrad(.30, je(voll=36, pc=36, q=24), .06, EIS, je(voll=6, pc=6, q=4), MESSING, 0, seiten=je(voll='vhai', pc='hai', q='ha', pcf='', qf='')).t(0, 0, -.545) + welle((0, 0, -.62), (0, 0, .36), .030, STAHL, (16, 8, 5)); a.teil(D.t(X, Y2, 0), (X, Y2, 0), dreht_(-2, (0, 0, 1)))
    # Kurbelwelle mit Ritzel, Kurbelwangen und Schwungrad
    K = zahnrad(.10, je(voll=12, pc=12, q=8), .07, STAHL, 0, MESSING, je(voll=15, pc=15, q=22.5), seiten=je(voll='vhai', pc='ha', q='ha', pcf='', qf='')).t(0, 0, -.545) + welle((0, 0, -.62), (0, 0, .42), .028, STAHL, (16, 8, 5)) + welle((0, 0, .58), (0, 0, .80), .030, STAHL, (16, 8, 5)) + welle((HUB, 0, .41), (HUB, 0, .59), .024, MESSING, (14, 7, 5))
    for z in (.42, .58): V = np.concatenate([np.stack([np.cos(w) * .055 + HUB, np.sin(w) * .055], 1) if e else np.stack([np.cos(w) * .17, np.sin(w) * .17], 1) for e, w in ((1, np.linspace(-1.2, 1.2, je(voll=9, pc=5, q=3))), (0, np.linspace(1.9, TAU - 1.9, je(voll=17, pc=8, q=5))))]); K = K + platte(V, .035, .006 if S.art == 'voll' else 0, 'eisen', EIS2, .45).t(0, 0, z - .0175)
    R = .66; fr = achse(rund([(R - .085, -.040), (R - .012, -.048), (R, -.036), (R, .036), (R - .012, .048), (R - .085, .040), (R - .085, -.040)], (84, 26, 14), 'lack', ROT, .2, 30), (0, 0, 0), (0, 0, 1)) + (achse(rund([(R - .060, .0455), (R - .052, .050), (R - .040, .050), (R - .032, .0455)], (84, 26, 14), 'metall', MESSING, .9), (0, 0, 0), (0, 0, 1)) if S.art != 'q' else M())
    for i in range(6):
        w = i * TAU / 6; P = [(np.cos(w + .42 * np.sin(t * np.pi)) * (.07 + t * (R - .13)), np.sin(w + .42 * np.sin(t * np.pi)) * (.07 + t * (R - .13)), 0) for t in np.linspace(0, 1, je(voll=15, pc=5, q=3))]; fr = fr + rohr(P, lambda t: 1.15 - .45 * t, 8, 'lack', ROT, .2, quer=np.array([[np.cos(q) * .022, np.sin(q) * .034] for q in np.arange(je(voll=12, pc=6, q=4)) * TAU / je(voll=12, pc=6, q=4)]), up=(0, 0, 1))
    fr = fr + achse(rund([(0, -.07), (.085, -.07), (.092, -.05), (.092, .05), (.070, .075), (.040, .085), (0, .085)], (30, 12, 6), 'metall', MESSING, .9), (0, 0, 0), (0, 0, 1)) + bolzen([((x, y, .047), (0, 0, 1)) for x, y in kranzpunkte(12, R - .046, .26)], .014, MESSING, 'sechs'); K = K + fr.t(0, 0, .72); a.teil(K.t(X, Y1, 0), (X, Y1, 0), dreht_(T1, (0, 0, 1)))
    # Kreuzschleife: Schieber mit waagrechtem Schlitz, Kolbenstange nach oben, Speisepumpe unten
    sl = HUB + .035; q = zug(2 * sl + .10, .036, .052, STAHL, g=.6).t(0, .052, 0) + zug(2 * sl + .10, .036, .052, STAHL, g=.6).t(0, -.052, 0) + sum((zug(.038, .14, .052, STAHL, g=.6).t(s * (sl + .032), 0, 0) + (zug(.032, .11, .078, MESSING, 'metall', .9).t(s * (sl + .064), 0, 0) if S.art != 'q' else M()) for s in (-1, 1)), M()) + welle((0, .06, 0), (0, .60, 0), .020, STAHL, (14, 7, 5)) + welle((0, -.06, 0), (0, -.60, 0), .017, STAHL, (14, 7, 5)) + (rund([(.020, .07), (.036, .075), (.036, .11), (.020, .125)], (14, 7, 5), 'metall', MESSING, .9) if S.art != 'q' else M())
    a.teil(q.t(X, Y1, .50), (X, Y1, 0), Gleichtakt('starr', bob=HUB, bob_c=T1))
    # Ständer, Gleitbahnen, Zylinder
    for s in (-1, 1): a += (rund(spline([(.052, .171), (.052, .20), (.034, .24), (.026, .72), (.028, 1.20), (.045, 1.25), (.045, 1.28)], 3), (20, 7, 6), 'lack', PETROL, .2, 40) if S.art != 'q' else welle((0, .171, 0), (0, 1.28, 0), .036, PETROL, (20, 9, 4), 'lack', .2)).t(X + s * .315, 0, .50); a += zug(.026, .92, .045, STAHL, g=.6).t(X + s * .262, .78, .50); a += zug(.09, .05, .05, EIS2).t(X + s * .29, .36, .50) + zug(.09, .05, .05, EIS2).t(X + s * .29, 1.22, .50) if S.art != 'q' else M()
    a += zug(.78, .045, .27, EIS2).t(X, 1.302, .50); a += bolzen([((X + x, 1.325, .50 + z), (0, 1, 0)) for x in (-.35, .35) for z in (-.10, .10)], .016, MESSING, 'sechs')
    a += (rund([(.150, 1.325), (.150, 1.352), (.118, 1.355), (.118, 1.70), (.150, 1.703), (.150, 1.735), (.055, 1.742), (.045, 1.775), (0, 1.785)], (36, 14, 7), 'eisen', EIS2, .35) + rund([(.117, 1.39), (.128, 1.39), (.128, 1.66), (.117, 1.66)] if S.art != 'q' else [(.128, 1.36), (.128, 1.69)], (36, 14, 7), 'eiche', HOLZ2, 0, laengs=True)).t(X, 0, .50); a += sum((reif((X, y, .50), (0, 1, 0), .127, .022, MESSING, .006, (36, 14, 7), 'metall', .9) for y in ((1.43, 1.62) if S.art != 'q' else ())), M()); a += bolzen([((X + x, 1.735, .50 + z), (0, 1, 0)) for x, z in kranzpunkte(8, .134)] + [((X + x, 1.352, .50 + z), (0, 1, 0)) for x, z in kranzpunkte(8, .136)], .012, MESSING, 'sechs')
    a += zug(.10, .24, .12, PETROL, 'lack', .2).t(X - .165, 1.53, .50); a += rohr_([(-.82, 1.56, 0), (-.74, 1.74, .04), (-.50, 1.82, .22), (-.10, 1.80, .44), (X - .18, 1.74, .50), (X - .165, 1.62, .50)], .034, MESSING, (18, 9, 5), 'metall', .85, 8); a += flansch((-.50, 1.82, .22), (.4, 0, .22), .060, .03, EIS2, 6, br=.009) + flansch((X - .165, 1.655, .50), (0, 1, 0), .055, .02, EIS2, 6, br=.008) if S.art in ('voll', 'pc') else M()
    a += (rund([(.075, .171), (.075, .20), (.052, .205), (.052, .44), (.062, .445), (.062, .475), (.022, .50)], (24, 9, 5), 'metall', MESSING, .9)).t(X, 0, .50); a += rohr_([(X - .05, .30, .50), (X - .25, .30, .50), (X - .42, .28, .40), (B[0] + .34, .42, .12)], .020, MESSING, (12, 7, 4), 'metall', .85)
    dampf(a, (X + .17, 1.40, .52), .30, .030, 3, 9, seed=5)
    # Fliehkraftregler
    if F_:
        gx, gy, gz = X + .27, 1.325, .50; a += rund([(0, 0), (.040, 0), (.040, .02), (.016, .035), (.016, .10), (0, .10)], (16, 8, 5), 'metall', MESSING, .9).t(gx, gy, gz); r = welle((0, .08, 0), (0, .34, 0), .008, STAHL, (8, 5, 3)) + rund([(.010, .30), (.022, .30), (.022, .33), (0, .345)], (12, 7, 5), 'metall', MESSING, .9)
        for s in (-1, 1): r = r + kugel(.034, je(voll=16, pc=10, q=voll_(5)), 'metall', MESSING, .9).t(s * .095, .185, 0) + welle((s * .012, .32, 0), (s * .095, .185, 0), .0055, STAHL, (7, 4, 3)) + (welle((s * .060, .245, 0), (s * .012, .175, 0), .0045, STAHL, (6, 4, 3)) + rund([(.009, .165), (.018, .165), (.018, .185), (.009, .185)], (12, 7, 5), 'metall', MESSING, .9) if S.art != 'q' else M())
        a.teil(r.t(gx, gy, gz), (gx, gy, gz), dreht(9))
    # Seilbock mit Scheibe, Seil und Haken
    E = A_(1.30, 1.60); De = A_(X, Y2); rt, rs, zs = .235, .150, -.075; d = E - De; l = np.linalg.norm(d); w = np.arctan2(d[1], d[0]) + np.arcsin((rt + rs) / l); p1 = De + rt * A_(np.cos(w - np.pi / 2), np.sin(w - np.pi / 2)); p2 = E + rs * A_(np.cos(w + np.pi / 2), np.sin(w + np.pi / 2)); wb = np.linspace(w + np.pi / 2, 0, je(voll=14, pc=7, q=4, pcf=3, qf=3))
    a += seil(np.array([(*p1, zs)] + [(*(p1 + (p2 - p1) * t), zs) for t in (.33, .66)] + [(E[0] + np.cos(v) * rs, E[1] + np.sin(v) * rs, zs) for v in wb]), .016, SEILC, 5 if S.art == 'pc' else None)
    for z in (-.115, .115): a += kante((.86, .17, zs + z * 1.5), (E[0], E[1] + .05, zs + z), .085, .06, HOLZ, f=.012); a += kante((1.18, .17, zs + z * 1.5), (E[0] + .01, E[1] + .02, zs + z), .080, .055, HOLZ3, f=.012)
    a += kante((1.02, .72, zs - .16), (1.02, .72, zs + .16), .07, .06, HOLZ2, n=(1, 0, 0), f=.01) if F_ else M(); a += welle((*E, zs - .17), (*E, zs + .17), .020, STAHL, (14, 7, 5)); a += bolzen([((*E, zs + s * .172), (0, 0, s)) for s in (-1, 1)], .032, MESSING, 'sechs')
    s_ = achse(rund([(.105, -.030), (rs + .020, -.030), (rs - .004, -.008), (rs - .004, .008), (rs + .020, .030), (.105, .030), (.105, -.030)], (40, 14, 7), 'eisen', EIS, .4), (0, 0, 0), (0, 0, 1)) + sum((zug(.10, .030, .022, EIS).t(.065, 0, 0).r(0, 0, i * 360 / je(voll=5, pc=5, q=3)) for i in range(je(voll=5, pc=5, q=3))), M()) + achse(rund([(0, -.04), (.032, -.04), (.032, .04), (0, .04)], (16, 8, 5), 'metall', MESSING, .9), (0, 0, 0), (0, 0, 1)); a.teil(s_.t(*E, zs), (*E, zs), dreht(3, (0, 0, 1)))
    xh = E[0] + rs; H = seil([(xh, 1.60, zs), (xh, 1.30, zs), (xh, .98, zs)], .016, SEILC, 5 if S.art == 'pc' else None) + rund([(.022, .90), (.034, .92), (.034, .97), (.020, 1.0)], (16, 8, 5), 'metall', MESSING, .9).t(xh, 0, zs) + haken(.055, .015).t(xh, .91, zs) + (kugel(.045, 14, 'eisen', EIS2, .4, .9).t(xh, .885, zs) if S.art != 'q' else M()); a.teil(H, (xh, 1.60, zs), pendelt(2.5, 3, (.5, 0, 1)))
    # Steuerhebel
    if F_:
        a += zug(.24, .10, .14, EIS2).t(-.36, .22, .50)
        for i, (x, w, c) in enumerate(((-.43, 12, ROT), (-.36, -8, MESSING), (-.29, 4, ROT))[:je(voll=3, pc=3, q=1)]): p = (x, .26, .50); m = welle((0, 0, 0), (0, .44, 0), .011, STAHL, (10, 5, 4)) + rund(spline([(0, .56), (.022, .55), (.024, .50), (.014, .43)], 2), (14, 7, 5), 'lack' if c == ROT else 'metall', c, .4, 60); a.teil(m.r(w, 0, 0).t(*p), p, pendelt(1.6, 20 + 3 * i, (1, 0, 0), ph=.3 * i))


# ---------------------------------------------------------------- Bohrer
def kegelgang(z0, z1, r0, r1, um, w0, n): t = np.linspace(0, 1, n); w = w0 + t * um * TAU; r = r0 + (r1 - r0) * t; return np.stack([np.cos(w) * r, np.sin(w) * r, z0 + (z1 - z0) * t], 1)


@modell('Bohrer', 'Dampfbohrer', 'Maschinen', 'EL_Bohrer', ao=.35, note='Bohrkopf mit Meißelzähnen dreht sich, Ritzel treibt den Zahnkranz (3:1), Kipphebel und Kolben, zwei Schlote rauchen, Lampen flackern')
def bohrer(a):
    F_ = nah(); YB = .95
    # Raupen
    for s in (-1, 1):
        x = s * .675; r = .20; yc, z0, z1 = .235, -.60, .60
        if F_ and S.art != 'q':
            L = 2 * (z1 - z0) + TAU * r; n = je(voll=38, pc=18)
            for i in range(n):
                t = (i + .5) / n * L; k = z1 - z0
                if t < k: p, w = (yc - r, z0 + t), 0
                elif t < k + np.pi * r: v = (t - k) / r; p, w = (yc - r * np.cos(v), z1 + r * np.sin(v)), v
                elif t < 2 * k + np.pi * r: p, w = (yc + r, z1 - (t - k - np.pi * r)), np.pi
                else: v = (t - 2 * k - np.pi * r) / r; p, w = (yc + r * np.cos(v), z0 - r * np.sin(v)), np.pi + v
                m = zug(.34, .030, L / n * .86, EIS2, f=.005) + (zug(.34, .030, .022, EIS, f=0).t(0, -.024, 0) if S.art == 'voll' or i % 2 else M()); m = m + (sum((dreh([(0, .009), (.009, .007), (.012, 0)], 10, 'metall', EIS3, .8, hart=40, laengs=False).r(180, 0, 0).t(dx, -.015, .024) for dx in (-.11, .11)), M()) + zug(.05, .035, .03, EIS, f=0).t(0, .028, 0) if S.art == 'voll' else M()); a += m.r(-np.degrees(w), 0, 0).t(x, p[0], p[1])
        else: w = np.linspace(0, TAU, 9)[:-1] + .39; P = np.array([(x, yc + np.sin(v) * (r + .012), np.cos(v) * (r + .012) + np.sign(np.cos(v)) * .60) for v in w]); a += rohr(np.vstack([P, P[:1]]), 1, 4, 'eisen', EIS2, .3, quer=np.array([(-.17, -.025), (.17, -.025), (.17, .025), (-.17, .025)]), geschlossen=True, runde=False, up=(1, 0, 0)) if False else zug(.34, .43, 1.62, EIS2).t(x, .225, 0)
        if S.art != 'qf' and S.art != 'pcf':
            for z in (-.60, -.20, .20, .60) if S.art != 'q' else (-.55, 0, .55): a += rad_(.165, .12, 6, c=EIS, nabe=.34, voll=True).r(0, 0 if s > 0 else 180, 0).t(x + s * .05, yc, z) if S.art == 'voll' else achse(rund([(.165, -.06), (.165, .06), (.13, .035), (.055, .015)] if S.art == 'pc' else [(.165, .0), (.055, .012)], (0, 12, 8), 'eisen', EIS) + rund([(.056, .0), (.050, .065), (0, .072)], (0, 8, 5), 'metall', MESSING, .8), (x + s * (.05 if S.art == 'pc' else .172), yc, z), (s, 0, 0))
            a += zug(.36, .025, 1.30, PETROL, 'lack', .2).t(x, .475, 0); a += bolzen([((x + s * .15, .488, z), (0, 1, 0)) for z in np.linspace(-.58, .58, 7)], .013, MESSING)
    # Fahrgestell
    a += zug(1.02, .16, 1.60, PETROL2, 'lack', .2, .014).t(0, .47, .02); a += zug(.70, .10, .30, PETROL, 'lack', .2).t(0, .57, .52) if F_ else M(); a += bolzen([((s * .513, .47 + y, z), (s, 0, 0)) for s in (-1, 1) for z in np.linspace(-.72, .74, 9) for y in (-.05, .05)], .012, MESSING)
    for z in (-.60, .25): V = np.array([[-.42, .55], [.42, .55], [.34, .72], [.30, .86], [-.30, .86], [-.34, .72]]); a += platte(V, .08, .008 if S.art == 'voll' else 0, 'lack', PETROL, .2).t(0, 0, z - .04)
    # Kessel mit Holzverkleidung
    kn = je(voll=22, pc=14, q=9, pcf=7, qf=6); Zv, Zh = -.72, .56
    if S.art == 'voll':
        for i in range(kn): w = i * 360 / kn; a += quader(TAU * .335 / kn - .004, .030, Zh - Zv, 'eiche', .006, 2, [HOLZ, HOLZ3, HOLZ2][i % 3]).t(0, .325, (Zv + Zh) / 2).r(0, 0, w).t(0, YB, 0)
    else: a += achse(dreh([(.340, Zv), (.340, Zh)], voll_(kn), 'eiche', HOLZ, hart=10), (0, YB, 0), (0, 0, 1))
    ax = lambda m: achse(m, (0, YB, 0), (0, 0, 1)); N = (44, 18, 10)
    for z in (Zv + .03, -.28, .16, Zh - .03): a += ax(bauchreif(.334, .024, .056, z, (44, 14, 9))); a += bolzen([((x, YB + y, z), (x, y, 0)) for x, y in kranzpunkte(je(voll=16, pc=8, q=4), .356, .2)], .012, EIS2)
    a += ax(rund([(0, Zh), (.345, Zh), (.345, Zh + .03), (.20, Zh + .055), (0, Zh + .06)], N, 'eisen', EIS2, .35, 40)) + ax(rund([(0, Zv), (.345, Zv), (.330, Zv - .03), (.10, Zv - .04), (0, Zv - .04)][::-1], N, 'eisen', EIS2, .35, 40)); a += bolzen([((x, YB + y, Zh + .034), (0, 0, 1)) for x, y in kranzpunkte(14, .305)], .013, MESSING, 'sechs')
    # Führerstand: Feuertür, Uhren, Hebel, Sitz
    if F_:
        a += achse(rund([(0, 0), (.115, 0), (.115, .025), (.09, .035), (0, .035)], (26, 12, 8), 'eisen', EIS), (0, YB - .10, Zh + .045), (0, 0, 1)); a += sum((quader(.11, .014, .01, 'weiss', 0, 0, '#ff8a30').stoff('gluehen').t(0, YB - .13 + .030 * i, Zh + .083) for i in range(je(voll=3, pc=3, q=2))), M()); a.licht.append((0, YB - .1, Zh + .2)); uhr(a, (-.15, YB + .13, Zh + .080), .062, 0, 30, 0, 1); uhr(a, (.15, YB + .13, Zh + .080), .062, 0, 75, 0, 2); uhr(a, (0, YB + .20, Zh + .080), .042, 0, 50, 0, 3) if S.art != 'q' else None
        for i, x in enumerate((-.40, -.33, .33, .40)[:je(voll=4, pc=4, q=1)]): p = (x, .56, .66); a.teil((welle((0, 0, 0), (0, .36, 0), .010, STAHL, (9, 5, 3)) + rund([(0, .46), (.020, .45), (.021, .41), (.011, .35)], (12, 6, 4), 'lack', ROT if i % 2 else PETROL, .3, 60)).r(-8 + 6 * i, 0, 0).t(*p), p, pendelt(2.0, 18 + 2 * i, (1, 0, 0), ph=.25 * i))
        a += quader(.46, .05, .20, 'leder', .02, 0, '#8a5a3c').t(0, .66, .76); a += zug(.40, .05, .16, EIS2).t(0, .61, .76); a += zug(.94, .03, .16, EIS2).t(0, .40, .79) if S.art != 'q' else M(); p = (.36, .86, Zh + .10); a.teil(handrad(.085).t(*p), p, pendelt(16, 2, (0, 0, 1)))
    # Schlote
    for s in (-1, 1): a += (rund([(.050, 1.12), (.050, 1.50), (.072, 1.53), (.076, 1.60), (.066, 1.62), (.048, 1.62), (.045, 1.50), (0, 1.50)], (22, 10, 5), 'eisen', EIS2, .35) + (rund([(.049, 1.30), (.060, 1.30), (.060, 1.34), (.049, 1.34)], (22, 10, 5), 'metall', MESSING, .9) if S.art != 'q' else M())).t(s * .235, 0, .40); dampf(a, (s * .235, 1.58, .40), .50, .050, 3, 6, '#7c7688', 6 + s)
    # Kolben und Kipphebel auf dem Kessel
    if F_:
        kb, yk, zk = .15, 1.555, -.22; w = 13.0; b = kb * np.sin(np.radians(w)); a += sum(((rund([(.075, 1.24), (.075, 1.29), (.056, 1.295), (.056, 1.41), (.068, 1.415), (.068, 1.44), (.02, 1.45)], (24, 10, 5), 'eisen', EIS2, .4) + (rund([(.055, 1.33), (.063, 1.335), (.063, 1.37), (.055, 1.375)], (24, 10, 5), 'metall', MESSING, .9) if S.art != 'q' else M())).t(0, 0, zk + s * kb) for s in (-1, 1)), M())
        a += sum((zug(.022, .34, .07, PETROL, 'lack', .2).t(s * .052, 1.42, zk) for s in (-1, 1)), M()) + welle((-.075, yk, zk), (.075, yk, zk), .016, STAHL, (12, 6, 4)); a += bolzen([((s * .076, yk, zk), (s, 0, 0)) for s in (-1, 1)], .024, MESSING, 'sechs')
        a.teil((platte(np.array([[-.175, -.014], [0, -.034], [.175, -.014], [.175, .014], [0, .040], [-.175, .014]]), .040, .006 if S.art == 'voll' else 0, 'metall', MESSING, .9).t(0, 0, -.020).r(0, 90, 0)).t(0, yk, zk), (0, yk, zk), pendelt(w, 12, (1, 0, 0)))
        for s, ph in ((-1, 0), (1, .5)): a.teil((welle((0, 1.40, 0), (0, yk - .012, 0), .013, STAHL, (10, 6, 4)) + (kugel(.022, 10, 'metall', MESSING, .9).t(0, yk - .012, 0) if S.art != 'q' else M())).t(0, 0, zk + s * kb), (0, yk, zk), Motion('starr', bob=b, bob_c=12, ph=ph))
        a += rohr_([(0, 1.27, .10), (0, 1.36, .12), (.10, 1.40, .22), (.22, 1.33, .36)], .022, MESSING, (12, 7, 4), 'metall', .85)
    # Stirnlampen
    for s in (-1, 1): p = (s * .37, 1.18, -.62); a += achse(rund([(0, -.03), (.045, -.03), (.070, .04), (.076, .085), (.066, .088), (.062, .070)], (24, 11, 6), 'metall', MESSING, .9), p, (0, 0, -1)); a += zug(.03, .16, .04, EIS2).t(s * .34, 1.09, -.61) if F_ else M(); L = achse(rund([(.064, 0), (.05, .008), (0, .012)], (20, 10, 6), 'weiss', '#fff0c8', 0, 80), (p[0], p[1], -.692), (0, 0, -1)).stoff('licht'); a.licht.append((p[0], p[1], -.75)); a.teil(L, (p[0], p[1], -.69), flackert(.025, 15 + 2 * s)) if F_ else a.__iadd__(L)
    # Getriebe: Zahnkranz am Bohrkopf, Ritzel darunter
    zg = -.865; G = zahnrad(.2625, je(voll=36, pc=36, q=24), .070, EIS, 6, MESSING, 0, seiten=je(voll='vhai', pc='va', q='va', pcf='', qf='')).t(0, 0, zg) + welle((0, 0, -.74), (0, 0, -1.02), .050, STAHL, (18, 9, 6)); a.teil((zahnrad(.0875, je(voll=12, pc=12, q=8), .080, STAHL, 0, MESSING, je(voll=15, pc=15, q=22.5), seiten=je(voll='vhai', pc='vha', q='va', pcf='', qf='')).t(0, 0, zg) + welle((0, 0, -.74), (0, 0, -.93), .024, STAHL, (12, 7, 5))).t(0, .60, 0), (0, .60, 0), dreht_(9, (0, 0, 1))) if F_ else None
    a += sum((zug(.07, .10, .26, PETROL2, 'lack', .2).t(s * .30, .60, -.86) for s in (-1, 1)), M()) if F_ else M()
    # Bohrkopf: Kegel, Gänge, Meißelzähne
    Z0, Z1, R0 = -.985, -2.30, .455; prof = [(0, Z0 + .03), (R0 - .02, Z0 + .03), (R0 + .035, Z0), (R0 + .035, Z0 - .07), (R0, Z0 - .085), (R0, Z0 - .11), (.355, -1.42), (.225, -1.78), (.105, -2.08), (.028, Z1), (0, -2.324)]; g_ = (56, 22, 9); G = G + achse(rund([(r_, -z) for r_, z in prof[4:]], g_, 'eisen', '#a4adc2', .7, 40), (0, 0, 0), (0, 0, -1)) + achse(rund([(r_, -z) for r_, z in prof[:5]], g_, 'metall', MESSING, .9), (0, 0, 0), (0, 0, -1)); G = G + bolzen([((x, y, Z0 - .035), (x, y, 0)) for x, y in kranzpunkte(16, R0 + .035)], .018, EIS2, 'sechs')
    rr = lambda z: np.interp(-z, [-q[1] for q in prof[4:]], [q[0] for q in prof[4:]])
    if F_:
        gg = je(voll=3, pc=3, q=2)
        for k in range(gg):
            n = je(voll=90, pc=30, q=12); z = np.linspace(Z0 - .10, -2.24, n); w = k * TAU / gg - np.linspace(0, 1, n) ** 1.0 * 1.9 * TAU; r = np.array([rr(q) for q in z]) + .012; P = np.stack([np.cos(w) * r, np.sin(w) * r, z], 1); q = np.array([(-.018, -.03), (.018, -.03), (.007, .034), (-.007, .034)]); T = np.gradient(P, axis=0); T = T / np.linalg.norm(T, axis=1, keepdims=True); O = np.stack([np.cos(w), np.sin(w), 0 * w], 1); B_ = np.cross(T, O); B_ /= np.linalg.norm(B_, axis=1, keepdims=True); sk = np.linspace(1, .45, n)[:, None]
            Rg = np.stack([P + (B_ * a_ + O * b_) * sk for a_, b_ in q], 1); V = np.repeat(np.concatenate([Rg, Rg[:, :1]], 1), 2, 1)[:, 1:-1].reshape(-1, 3); m_ = 8; F = bau._gitter(n, m_); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; g3 = M(V, np.zeros_like(V), uv('eisen', np.repeat(s_, m_), np.tile([0, .03, .03, .06, .06, .075, .0, .03], n), k * .3), None, np.full(len(V), .5), F); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); mi = np.repeat(P, m_, 0); g3.F = F if (fn * (V[F].mean(1) - mi[F[:, 0]])).sum() > 0 else F[:, ::-1]
            g3.F = g3.F[(np.arange(m_ - 1)[None].repeat(n - 1, 0).ravel()[np.r_[0:(n - 1) * (m_ - 1), 0:(n - 1) * (m_ - 1)]] % 2) == 0]; g3.K = np.zeros(len(g3.F), int); g3.N = _harte(V, g3.F, m_); G = G + g3.f(EIS2)
            for i in range(je(voll=15, pc=9, q=4)):
                t = (i + .5) / je(voll=15, pc=9, q=4); j = int(t * (n - 1)); gr = (1.0 - .55 * t) * je(voll=1, pc=1.15, q=1.5); o = norm(O[j] + T[j] * .55); c = MESSING if (i + k) % 3 == 0 else STAHL
                z_ = dreh([(0, .115), (.012, .10), (.030, .0), (.034, -.02), (0, -.02)] if S.art == 'voll' else [(0, .11), (.032, 0), (0, -.02)], voll_(4), 'metall', c, .8, hart=10, laengs=False)
                if S.art == 'voll': z_ = z_ + rund([(.030, -.02), (.044, -.015), (.044, .012), (.032, .018)], (12, 6, 5), 'eisen', EIS2, .4)
                G = G + achse(z_.s_(gr), P[j] + O[j] * .030 * sk[j], o)
    a.teil(G.t(0, YB, 0), (0, YB, 0), dreht_(-3, (0, 0, 1)))
    if F_:
        for s in (-1, 1): a += tafel(.20, .16, .014, '#2c3040', MESSING, .052).r(0, 90 * s, 0).t(s * .513, .47, -.02)
        P = [(-.44, .56, -.30), (-.47, .68, -.28), (-.40, .86, -.24), (-.335, .92, -.22)]; a += rohr_(P, .020, MESSING, (12, 7, 4), 'metall', .85); a += rohr_([(q[0] * -1, q[1], q[2] + .1) for q in P], .020, MESSING, (12, 7, 4), 'metall', .85) if S.art != 'q' else M()


def _harte(V, F, m):
    """Normalen je Längsstreifen eines Leistenprofils (Kanten bleiben hart)."""
    N = np.zeros_like(V); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    for k in range(3): np.add.at(N, F[:, k], fn)
    return norm(N)


# ---------------------------------------------------------------- Dampfrohr
@modell('Dampfrohr', 'Dampfleitung mit Düse', 'Maschinen', 'EL_Dampfrohr', ao=.35, wand=False, note='Wandteil, Schauseite −Z; Düse bei y 1.15. Handrad dreht hin und her, Zeiger zittert, an der Stopfbuchse zischt es')
def dampfrohr(a):
    y, z = 1.15, -.20; n = (30, 13, 8); L = 1.29; mund = lambda x0, x1, r, c, st='lack', g=.2: achse(rund([(0, 0), (r, 0), (r, x1 - x0), (0, x1 - x0)], n, st, c, g), (x0, y, z), (1, 0, 0))
    a += mund(-L, -.215, .092, PETROL) + mund(.215, L, .092, PETROL)
    if fern(): a += achse(rund([(0, 0), (.21, 0), (.21, .30), (0, .30)], n, 'eisen', EIS2), (0, y, z + .12), (0, 0, -1)); a += sum((welle((s * .74, 0, z), (s * .74, y, z), .055, EIS2, (8, 6, 4), 'eisen', .3) for s in (-1, 1)), M()); return
    for x in (-1.265, -1.235, -.62, -.59, .59, .62, 1.235, 1.265): a += flansch((x, y, z), (1 if x > 0 else -1, 0, 0), .142, .026, EIS2, 8, br=.013)
    for x in (-.94, .94): a += reif((x, y, z), (1, 0, 0), .092, .045, MESSING, .008, n, 'metall', .9)
    # Düsenkopf
    a += achse(rund([(0, -.13), (.150, -.13), (.205, -.08), (.225, 0), (.225, .06), (.205, .10), (.17, .13), (0, .13)], (44, 18, 10), 'eisen', EIS2, .35, 35), (0, y, z), (0, 0, -1)); a += sum((reif((s * .235, y, z), (1, 0, 0), .10, .05, EIS, .03, n) for s in (-1, 1)), M())
    a += achse(rund([(.232, .02), (.245, .02), (.245, .06), (.232, .06)], (44, 18, 10), 'metall', MESSING, .9), (0, y, z), (0, 0, -1)); a += achse(rund([(.165, .125), (.165, .20), (.145, .27), (.150, .36), (.185, .405), (.188, .418), (.160, .418), (.130, .36), (.128, .27), (0, .27)], (40, 16, 9), 'metall', MESSING, .85, 35), (0, y, z), (0, 0, -1))
    a += bolzen([((x, y + q, z - .127), (0, 0, -1)) for x, q in kranzpunkte(12, .188)], .015, MESSING, 'sechs')
    for i in range(je(voll=5, pc=5, q=3)): q = (i - (je(voll=5, pc=5, q=3) - 1) / 2) * je(voll=.054, pc=.054, q=.09); l = 2 * np.sqrt(max(.001, .150 ** 2 - q * q)); a += zug(l, .016, .02, EIS2).r(-25, 0, 0).t(0, y + q, z - .385)
    a += achse(rund([(0, 0), (.118, 0)], (24, 12, 8), 'weiss', '#ff7030', 0), (0, y, z - .275), (0, 0, -1)).stoff('gluehen') if S.art != 'q' else M()
    # Stützen auf Füßen
    for s in (-1, 1):
        x = s * .74; a += (rund([(.13, 0), (.13, .025), (.085, .035), (.062, .07), (.055, .12), (.055, y - .11), (.075, y - .095), (.075, y - .07)], (24, 11, 7), 'eisen', EIS2, .35, 35)).t(x, 0, z); a += sum((reif((x, q, z), (0, 1, 0), .055, .035, MESSING, .008, (24, 11, 7), 'metall', .9) for q in (.30, .86)), M()); a += reif((x, y, z), (1, 0, 0), .094, .07, EIS, .020, n); a += zug(.05, .07, .20, EIS).t(x, y - .02, z + .10); a += bolzen([((x + dx, .026, z + dz), (0, 1, 0)) for dx, dz in kranzpunkte(4, .108, .78)], .014, MESSING, 'sechs')
    # Ventil mit Handrad an der rechten Stütze (alt: x 0.74, y 0.675)
    p = (.741, .675, -.335); a += achse(rund([(.05, 0), (.068, 0), (.068, .045), (.040, .055), (.028, .10), (.018, .11), (.018, .14), (0, .14)], (22, 10, 6), 'metall', MESSING, .9), (.741, .675, z - .035), (0, 0, -1)); a.teil(handrad(.215, ROT, 5).r(0, 180, 0).t(*p), p, Motion('starr', osc=150, osc_c=1, axis=(0, 0, 1)))
    # Druckmesser oben und Entwässerung
    a += rohr_([(-.94, y + .08, z), (-.94, y + .13, z), (-.94, y + .14, z - .03), (-.94, y + .14, z - .07)], .014, MESSING, (10, 6, 4), 'metall', .9); uhr(a, (-.94, y + .135, z - .105), .082, 180, 30, 0, 1)
    a += rohr_([(-.38, y - .08, z), (-.38, y - .28, z - .01), (-.36, y - .36, z - .06), (-.36, y - .40, z - .13)], .024, MESSING, (12, 7, 4), 'metall', .85); a += flansch((-.38, y - .15, z), (0, 1, 0), .046, .02, EIS2, 6, br=.008) if S.art != 'q' else M(); pz = (-.36, y - .42, z - .15)
    if nah():
        a.teil(dreh(spline([(0, .026), (.004, .012), (.0085, 0), (.006, -.007), (0, -.009)], 2), voll_(je(voll=12, pc=6, q=4)), 'weiss', '#d8fbff', hart=180).stoff('aqua').t(*pz), pz, Motion('tropfen', bob=.33, bob_c=9, smax=1.0)); dampf(a, (.42, y + .10, z - .03), .30, .032, 3, 8, seed=8); dampf(a, (0, y, z - .36), .26, .045, 3, 6, seed=9)
        a += quader(.11, .07, .11, 'eisen', .01, 0, EIS, g=.3).t(.42, y + .06, z)


# ---------------------------------------------------------------- Förderkorb
@modell('Foerderkorb', 'Förderkorb', 'Maschinen', 'EL_Foerderkorb', ao=.45, note='Gitterkorb am Seil, pendelt kaum merklich; Lampe, Signalglocke und Kette schwingen')
def foerderkorb(a):
    m = M(); X, Z = .98, .86; F_ = nah(); mo = lambda **k: pendelt(.32, 2, (.45, 0, 1), **k); piv = (0, 5.29, 0)
    for s in (-1, 1): m = m + zug(2.20, .16, .11, EIS2, f=.012).t(0, .10, s * .94) + zug(.11, .16, 1.78, EIS2, f=.012).t(s * 1.055, .10, 0) + zug(2.20, .13, .11, EIS2, f=.012).t(0, 2.52, s * .94) + zug(.11, .13, 1.78, EIS2, f=.012).t(s * 1.055, 2.52, 0)
    m = m + sum((zug(2.225, .024, .118, MESSING, 'metall', .9, .004).t(0, y, s * .94) for s in (-1, 1) for y in (.17, 2.58)), M()) if F_ else m
    nb = je(voll=11, pc=11, q=6, pcf=1, qf=1)
    for i in range(nb): m = m + quader(2.02, .05, 1.76 / nb - .010 * F_, 'eiche', .006, 0, [HOLZ, HOLZ3, HOLZ2][i % 3]).t(0, .155, -.88 + 1.76 * (i + .5) / nb)
    for sx in (-1, 1):
        for sz in (-1, 1):
            m = m + kante((sx * X, .16, sz * Z), (sx * X, 2.48, sz * Z), .12, .12, PETROL, stoff='lack', f=.014)
            if F_:
                for y in (.27, 2.36): m = m + zug(.150, .18, .150, MESSING, 'metall', .9, .010).t(sx * X, y, sz * Z); m = m + bolzen([((sx * X, y, sz * (Z + .075)), (0, 0, sz)), ((sx * (X + .075), y, sz * Z), (sx, 0, 0))], .022, EIS2, 'sechs')
    st = lambda p, q, r=.0125: welle(p, q, r, EIS3, (9, 4, 3), 'eisen', .45)
    if F_:
        k = je(voll=9, pc=9, q=5)
        for s in (-1, 1): m = m + sum((st((s * X, .18, z), (s * X, 2.46, z), .0125 * je(voll=1, pc=1, q=1.4)) for z in np.linspace(-.74, .74, k)), M())
        m = m + sum((st((x, .18, -Z), (x, 2.46, -Z), .0125 * je(voll=1, pc=1, q=1.4)) for x in np.linspace(-.84, .84, k + 1)), M())
        for y in (.82, 1.42, 2.02): m = m + zug(1.84, .05, .022, EIS2, ax=0).t(0, y, -Z) + sum((zug(.022, .05, 1.60, EIS2).t(s * X, y, 0) for s in (-1, 1)), M())
        if S.art == 'voll': m = m + bolzen([((s * (X + .011), y, z), (s, 0, 0)) for s in (-1, 1) for y in (.82, 1.42, 2.02) for z in np.linspace(-.74, .74, 5)] + [((x, y, -Z - .011), (0, 0, -1)) for y in (.82, 1.42, 2.02) for x in np.linspace(-.84, .84, 5)], .011, MESSING)
        # Schiebegitter vorn, halb zusammengeschoben
        g = np.linspace(-.88, -.42, je(voll=8, pc=6, q=4)); m = m + sum((st((x, .20, Z), (x, 2.44, Z), .012) for x in g), M()) + sum((st((g[i], y + .30 * (i % 2), Z + .02), (g[i + 1], y + .30 * ((i + 1) % 2), Z + .02), .008) for i in range(len(g) - 1) for y in ((.40, .95, 1.50, 2.0) if S.art != 'q' else (.6, 1.6))), M()) + zug(.03, .12, .05, MESSING, 'metall', .9).t(g[-1], 1.25, Z + .03)
        for s in (-1, 1): m = m + kante((s * (X + .03), .30, .76), (s * (X + .03), 2.36, -.74), .085, .028, HOLZ3, n=(s, 0, 0), f=.006)
        m = m + sum((zug(.10, .26, .13, EIS2).t(s * 1.05, y, 0) + zug(.03, .22, .05, MESSING, 'metall', .9).t(s * 1.10, y, 0) for s in (-1, 1) for y in (.42, 2.24)), M())
    # Dach mit Blechbahnen und Zackenborte
    H = 2.80
    for s in (-1, 1): m = m + platte(np.array([[-1.10, -1.0], [1.10, -1.0], [.42, 0], [-.42, 0]]) * [1, 1.02], .03, .005 if S.art == 'voll' else 0, 'lack', PETROL2, .3).r(-90, 0, 0).r(np.degrees(np.arctan2(H - 2.58, 1.0)), 0, 0).t(0, H, 0).r(0, 0 if s > 0 else 180, 0) + platte(np.array([[-1.0, -1.10], [1.0, -1.10], [0, -.42]]) * [.99, 1], .03, 0, 'lack', PETROL2, .3).r(-90, 0, 0).r(np.degrees(np.arctan2(H - 2.58, .68)), 0, 0).t(0, H + .13, 0).r(0, 90 * s, 0) if False else m
    P = np.array([(-1.09, 2.585, -.985), (1.09, 2.585, -.985), (1.09, 2.585, .985), (-1.09, 2.585, .985)]); T_ = np.array([(-.22, H, -.16), (.22, H, -.16), (.22, H, .16), (-.22, H, .16)]); u0 = .3; D = M()
    for i in range(4):
        j = (i + 1) % 4; Q = np.array([P[i], P[j], T_[j], T_[i]]); nn = np.cross(Q[1] - Q[0], Q[3] - Q[0]); nn = norm(nn); nn = nn if nn[1] > 0 else -nn; bah = je(voll=7, pc=5, q=1, pcf=1, qf=1)
        for k in range(bah):
            t0, t1 = k / bah, (k + 1) / bah; V = np.array([Q[0] + (Q[1] - Q[0]) * t0, Q[0] + (Q[1] - Q[0]) * t1, Q[3] + (Q[2] - Q[3]) * t1, Q[3] + (Q[2] - Q[3]) * t0]); f = np.array([[0, 1, 2], [0, 2, 3]]); f = f if np.cross(V[1] - V[0], V[2] - V[0]) @ nn > 0 else f[:, ::-1]; D = D + M(V, np.tile(nn, (4, 1)), uv('lack', V @ norm(Q[1] - Q[0]), np.array([0, 0, .04, .04]), u0 + k * .13), np.full((4, 3), [1, .88][k % 2]), np.full(4, .25), f).f(PETROL) + (M(V - nn * .02, np.tile(-nn, (4, 1)), uv('lack', V @ norm(Q[1] - Q[0]), np.array([0, 0, .04, .04]), u0), None, None, f[:, ::-1]).f(PETROL2) if True else M())
            if S.art in ('voll', 'pc') and k: D = D + kante(V[0] + nn * .008, V[3] + nn * .008, .020, .022, EIS2, n=nn, f=.004, stoff='eisen')
    m = m + D + zug(.52, .06, .40, EIS2).t(0, H + .02, 0)
    if S.art in ('voll', 'pc'):
        for s in (-1, 1): m = m + sum((platte(np.array([[-.075, 0], [0, -.13], [.075, 0]]), .014, 0, 'metall', MESSING, .9).t(-1.02 + .17 * i, 2.475, s * .997 - .007) for i in range(13)), M())
    # Königsstange, Gehänge, Seil
    for s in (-1, 1): m = m + zug(.060, .74, .022, EIS, ax=1).r(0, 0, s * 41).t(s * .235, H + .30, 0)
    m = m + rund([(0, 3.30), (.06, 3.32), (.075, 3.40), (.05, 3.50), (.03, 3.56), (0, 3.56)], (22, 10, 6), 'metall', MESSING, .9, 50); m = m + bolzen([((s * .43, H + .10, e * .012), (0, 0, e)) for s in (-1, 1) for e in (-1, 1)] + [((0, 3.36, .075), (0, 0, 1)), ((0, 3.36, -.075), (0, 0, -1))], .024, MESSING, 'sechs')
    m = m + seil([(0, y, 0) for y in np.linspace(3.52, 5.29, 6)], .030, '#8a8490', 6 if S.art == 'pc' else None); m = m + (tau((0, 3.66, 0), (0, 1, 0), .028, 6, .010, 2) if S.art != 'q' else M())
    a.teil(m, piv, mo())
    if F_:
        Lp = laternenkorb('licht').t(0, 2.44, -.1); a.teil(Lp, (0, 2.46, -.1), pendelt(4, 3, (.4, 0, 1))); a.licht.append((0, 2.06, -.1)); q = (.62, 2.42, .60)
        a.teil((rund(spline([(.075, 0), (.070, .012), (.050, .05), (.042, .10), (.022, .125), (0, .13)], 3), (24, 11, 7), 'metall', MESSING, .9, 60) + rund([(.068, .004), (0, .06)], (24, 11, 7), 'eisen', EIS2, .3) + kugel(.018, 10, 'eisen', EIS2, .4).t(0, -.008, 0) + welle((0, .12, 0), (0, .20, 0), .008, EIS3, (8, 4, 3))).t(q[0], q[1] - .20, q[2]), q, pendelt(9, 5, (1, 0, .3)))
        a.teil((kette(2.46, 1.62, .075, .045, .008, EIS3, 7) if S.art != 'q' else seil([(0, 2.46, 0), (0, 1.62, 0)], .010)).t(-.70, 0, .62) + rund([(.012, 1.60), (.022, 1.58), (.020, 1.48), (0, 1.47)], (14, 7, 5), 'eiche', HOLZ2, 0, 50, True).t(-.70, 0, .62), (-.70, 2.46, .62), pendelt(3.5, 4, (.5, 0, 1), ph=.4))


# ---------------------------------------------------------------- Grubenlampen, Feuerkorb
def laternenkorb(mat='licht', kristalle=False):
    """Grubenlampe, hängt vom Ursprung: Bügelring, Blechhaube mit Zuglöchern, Schutzkorb, Glas, Ölbehälter mit Rautenzeichen."""
    n = (28, 11, 6); warm = {'licht': ('#ffe8a8', '#ffb050'), 'gruen': ('#d8ffd8' if S.art in ('voll', 'pc') else '#86eca6', '#58e088'), 'aqua': (AQ2, AQ)}[mat]; hu = {'licht': HOLZ2, 'gruen': PETROL, 'aqua': NAVY}[mat]; m = M()
    if fern():
        m = rund([(0, -.09), (.045, -.12), (.130, -.225), (0, -.225)], n, 'metall', '#c87840' if mat == 'licht' else PETROL, .3) + rund([(.082, -.225), (.082, -.455)], n, 'weiss', warm[0], 0).stoff(mat) + rund([(0, -.455), (.120, -.455), (.105, -.50), (0, -.54)], n, 'metall', MESSING, .8); return m
    k = je(voll=30, pc=11, q=7); w = np.linspace(0, TAU, k + 1); m = m + rohr(np.stack([np.cos(w) * .036, np.sin(w) * .036 - .043, 0 * w], 1), .0075, voll_(je(voll=9, pc=5, q=3)), 'metall', MESSING, .9, geschlossen=True)
    hc = '#d8844a' if mat == 'licht' else PETROL if mat == 'gruen' else NAVY
    m = m + rund(([(0, -.080), (.020, -.082), (.024, -.100), (.034, -.106), (.040, -.128), (.075, -.165), (.118, -.205), (.138, -.216), (.140, -.226), (.124, -.230), (.090, -.222), (0, -.222)] if S.art != 'q' else [(0, -.080), (.034, -.106), (.075, -.165), (.140, -.220), (0, -.226)]), n, 'lack' if mat != 'licht' else 'metall', hc, .45, 40)
    if S.art == 'voll': m = m + sum((quader(.012, .020, .004, 'weiss', 0, 0, '#1a1418').r(-50, 0, 0).t(0, -.144, .056).r(0, i * 45, 0) for i in range(8)), M()) + rund([(.137, -.212), (.145, -.221), (.137, -.230)], n, 'metall', MESSING, .9) + rund([(.033, -.100), (.042, -.110), (.036, -.120)], n, 'metall', MESSING, .9)
    if S.art in ('voll', 'pc') and not kristalle:   # Glas: bauchig, mit heller Flammenform in den Ecken
        G = rund([(.074 + .010 * np.sin(np.pi * i / gi), -.232 - .218 * i / gi) for gi in (je(voll=18, pc=6),) for i in range(gi + 1)], (40, 11, 6), 'weiss', None, 0, 80); y = (-.232 - G.P[:, 1]) / .218; th = np.arctan2(G.P[:, 2], G.P[:, 0]); fl = np.exp(-((y - .58) / .24) ** 2) * (.62 + .38 * np.cos(th * 2) ** 2); G.C = rampe(['#c86a20' if mat == 'licht' else '#2a8a58', warm[1], '#fffbe0' if mat == 'licht' else warm[0]], fl); m = m + G.stoff(mat)
    elif not kristalle: m = m + rund([(.078, -.226), (.078, -.455)], n, 'weiss', warm[0], 0, 80).stoff(mat)
    else: g = np.random.default_rng(4); m = m + sum((stab(.026 * f, .20 * f, 7400 + i, 'aqua', (AQT, AQ, AQ2), 6).r(ne, 0, 0).r(0, ri, 0).t(x, -.452, z) for i, (x, z, f, ne, ri) in enumerate(((0, 0, 1.0, 2, 0), (.030, .012, .74, 14, 70), (-.030, .010, .70, 15, -75), (.004, -.032, .62, 16, 180), (.006, .034, .52, 20, 0), (-.022, -.024, .42, 26, 220))[:je(voll=6, pc=5, q=3)])), M())
    z = je(voll=6, pc=6, q=4); m = m + sum((welle((np.cos(v) * .098, -.222, np.sin(v) * .098), (np.cos(v) * .098, -.460, np.sin(v) * .098), .0052 * je(voll=1, pc=1.1, q=1.5), EIS2, (8, 4, 3), 'eisen', .4) for v in np.arange(z) * TAU / z), M())
    if S.art != 'q': m = m + sum((rohr(np.stack([np.cos(w) * .098, 0 * w + y, np.sin(w) * .098], 1), .0045, voll_(je(voll=7, pc=3)), 'eisen', EIS2, .4, geschlossen=True) for y in ((-.30, -.38) if S.art == 'voll' else (-.34,))), M())
    m = m + rund([(0, -.452), (.108, -.452), (.120, -.460), (.120, -.476), (.102, -.482), (.108, -.518), (.092, -.530), (.070, -.532), (.050, -.540), (0, -.540)] if S.art == 'voll' else [(0, -.452), (.118, -.455), (.118, -.476), (.104, -.482), (.104, -.522), (.055, -.540), (0, -.540)] if S.art == 'pc' else [(0, -.452), (.118, -.455), (.104, -.522), (0, -.540)], n, 'metall', MESSING, .85, 35)
    if S.art == 'voll':
        for v in range(4): o = raute2d(.016, .022); i_ = raute2d(.009, .013); m = m + sum((platte(np.array([o[k_], o[(k_ + 1) % 4], i_[(k_ + 1) % 4], i_[k_]]), .004, 0, 'eisen', NAVY, .4, unten=False).t(0, -.500, .1035).r(0, 90 * v + 45, 0) for k_ in range(4)), M())
        m = m + achse(rund([(0, 0), (.014, 0), (.014, .012), (.009, .016), (0, .016)], (12, 6, 5), 'metall', '#c87840', .8), (0, -.468, .118), (0, 0, 1)) + bolzen([((np.cos(v) * .098, -.226, np.sin(v) * .098), (np.cos(v), 0, np.sin(v))) for v in np.arange(6) * TAU / 6], .009, EIS3)
    return m


def _lampe(a, mat, kr=False):
    m = laternenkorb(mat, kr); a.licht.append((0, -.34, 0))
    if fern(): a += m; return
    a.teil(m, (0, 0, 0), Motion('flackern', osc=3.2, osc_c=3, axis=(.35, 0, 1), smin=.988, smax=1.012, s_c=15, sy=1) if not kr else Motion('starr', osc=3.2, osc_c=3, axis=(.35, 0, 1), smin=.990, smax=1.010, s_c=4, sy=1))


@modell('Grubenlampe', 'Grubenlampe', 'Licht', 'EL_Grubenlampe', stufen=2, ao=.08, boden=False, note='Hängt vom Ursprung, pendelt, Licht flackert')
def grubenlampe(a): _lampe(a, 'licht')
@modell('Grubenlampe_Gruen', 'Grubenlampe, grün', 'Licht', 'EL_Grubenlampe_Gruen', stufen=2, ao=.08, boden=False, note='Schlagwetterlampe: grünes Glas, petrolfarbene Haube')
def grubenlampe_gruen(a): _lampe(a, 'gruen')
@modell('Grubenlampe_Kristall', 'Kristalllampe', 'Licht', 'EL_Grubenlampe', stufen=2, ao=.08, boden=False, note='Leuchtkristalle im Schutzkorb, das Licht atmet')
def grubenlampe_kristall(a): _lampe(a, 'aqua', True)


@modell('Feuerkorb', 'Feuerkorb', 'Licht', 'EL_Feuerkorb', stufen=2, ao=.3, note='Geschmiedete Schale auf Holzstamm, glühende Kohlen, lodernde Zungen, Funken')
def feuerkorb(a):
    a += rund([(.40, 0), (.43, .03), (.43, .12), (.37, .16), (.36, .22), (.29, .26), (0, .26)], (8, 8, 8), 'stein', NAVY, 0, 8); a += stempel((0, .24, 0), (0, .74, 0), .175, .150, HOLZ, 76, .0, risse=3)
    a += rund([(.10, .66), (.15, .68), (.27, .80), (.40, .90), (.445, .915), (.445, .935), (.40, .935), (.28, .85), (.10, .82), (0, .82)], (44, 18, 10), 'eisen', EIS2, .35, 35)
    a += rund([(.432, .885), (.478, .900), (.490, .935), (.478, .968), (.430, .968), (.418, .940)], (44, 18, 10), 'metall', MESSING, .9, 40)
    if not fern():
        a += reif((0, .32, 0), (0, 1, 0), .172, .06, EIS) + reif((0, .62, 0), (0, 1, 0), .158, .06, EIS); a += bolzen([((x * .45 / .45, .945, z), (x, 0, z)) for x, z in kranzpunkte(16, .485)], .016, EIS2); a += bolzen([((x, .32, z), (x, 0, z)) for x, z in kranzpunkte(8, .182)] + [((x, .62, z), (x, 0, z)) for x, z in kranzpunkte(8, .168)], .014, MESSING)
        for i in range(4): w = i * 90 + 45; a += (rohr(spline([(0, .30, .19), (0, .42, .22), (0, .60, .34), (0, .74, .40), (0, .86, .42)], je(voll=6, pc=2, q=1)), 1, 4, 'eisen', EIS, .4, quer=np.array([(-.022, -.008), (.022, -.008), (.022, .008), (-.022, .008)]), runde=False) + (tafel(.17, .13, .02, NAVY, MESSING, .045).t(0, .12, .395 - .015) if S.art != 'q' else M())).r(0, w, 0)
        for i in range(je(voll=16, pc=8, q=4)): w = i * 360 / je(voll=16, pc=8, q=4) + 20; a += rohr(spline([(0, .95, .45), (0, 1.02, .475), (0, 1.08, .455)], 3), lambda t: .013 * (1 - .75 * t), voll_(je(voll=8, pc=4, q=3)), 'eisen', EIS, .4).r(0, w, 0)
        if S.art != 'q': a += sum((kette(.90, .62, .062, .038, .007, EIS3, 3).t(np.cos(w) * .455, 0, np.sin(w) * .455) for w in ()), M()); P = lambda w0, w1: [(np.cos(w) * .45, .885 - .11 * np.sin((w - w0) / (w1 - w0) * np.pi), np.sin(w) * .45) for w in np.linspace(w0, w1, je(voll=15, pc=5))]; a += sum((rohr(P(i * TAU / 4, (i + 1) * TAU / 4), .008, voll_(je(voll=8, pc=3)), 'eisen', EIS3, .5) for i in range(4)), M())
        a += glutkohle((0, .925, 0), .36, 46, 77); a += rund([(.40, .88), (0, .93)], (30, 12, 8), 'kohle', '#6a4038', 0, 60)
        for i, (w, l) in enumerate(((20, .30), (140, .32), (255, .28))): a += stempel((np.cos(np.radians(w)) * .30, .93, np.sin(np.radians(w)) * .30), (-np.cos(np.radians(w + 25)) * .08, 1.10, -np.sin(np.radians(w + 25)) * .08), .038, .030, '#6a4a3a', 770 + i, stoff='altholz', n=je(voll=14, pc=6, q=4), seg=je(voll=9, pc=1, q=1))
    feuer(a, (0, .93, 0), .30, .76, 10, 78)


# ---------------------------------------------------------------- Ketten, Seil, Leiter, Holz
@modell('Kette', 'Hängende Kette', 'Ausbau', 'EL_Kette', stufen=2, ao=.06, boden=False, note='Einzelne Glieder, Messinghülse und Haken; pendelt um den Ursprung')
def kette_(a):
    y1 = -1.03
    if fern(): a += rohr([(0, 0, 0), (0, y1, 0)], 1, 4, 'eisen', EIS3, .4, quer=np.array([(-.034, -.012), (.034, -.012), (.034, .012), (-.034, .012)]), runde=False, zu=False) + haken(.072, .018).t(0, y1 - .03, 0); return
    
    with grob(q='qf'): m = kette(0, y1, *je(voll=(.104, .066, .0115), pc=(.125, .074, .0135), q=(.150, .085, .016), qf=(.175, .088, .017)), EIS3, 79)
    m = m + rund([(.018, y1 - .075), (.036, y1 - .070), (.040, y1 - .045), (.036, y1 - .005), (.026, y1 + .005), (0, y1 + .005)], (22, 9, 5), 'metall', MESSING, .9, 40) + haken(.072, .0165).t(0, y1 - .040, 0)
    if S.art == 'voll': m = m + rund([(.0362, y1 - .055), (.044, y1 - .05), (.0362, y1 - .045)], (22, 9, 5), 'metall', MESSING, .9) + rohr(spline([(.030, y1 - .10, 0), (.052, y1 - .12, 0), (.066, y1 - .155, 0)], 4), .004, 7, 'eisen', EIS2, .4)
    a.teil(m, (0, 0, 0), pendelt(3.2, 3, (.4, 0, 1)))


@modell('Seilrolle', 'Seilrolle', 'Ausbau', 'EL_Seilrolle', stufen=2, ao=.12, note='Aufgeschossenes Hanfseil in zwei Lagen mit Lederbändern, loses Ende')
def seilrolle(a):
    r = je(voll=.021, pc=.024, q=.034, pcf=.05, qf=.06); w = je(voll=5, pc=4, q=3, pcf=2, qf=2); Yo = .205 - r; a += _spule(.300 - r, .270 - r, r, Yo, w, r, 1); a += _spule(.235 - r, .225 - r, r, Yo - .012, w, r, 2) if S.art != 'qf' else M()
    if fern(): a += rohr([(.26, .05, .10), (.56, .02, .06)], .02, voll_(3), 'seil', SEILC, zu=False); return
    k = je(voll=30, pc=11, q=5); w_ = np.linspace(.2, 1.9 * TAU, k * 2); q = np.linspace(.272, .205, k * 2); a += seil(np.stack([np.cos(w_) * q, .186 + .004 * np.sin(w_ * 3), np.sin(w_) * q], 1), r * .95, SEILC, je(pc=5, q=3)) if S.art != 'q' else M()
    E = [(.262, .165, -.02), (.300, .110, .06), (.330, .040, .10), (.390, .023, .09), (.455, .022, .02), (.520, .022, .015)]; a += seil(spline(E, je(voll=8, pc=3, q=2)), r, SEILC, je(pc=5, q=3)); a += reif((.500, .022, .016), (1, 0, 0), .022, .022, '#8a4a34', .004, (14, 6, 4), 'leder', 0)
    if S.art != 'q':
        g = np.random.default_rng(80); a += sum((rohr(np.array([(.518, .022, .015), (.540, .020 + g.uniform(-.012, .012), .015 + g.uniform(-.014, .014)), (.560, .016 + g.uniform(-.012, .016), .015 + g.uniform(-.024, .024))]), .0035 * je(voll=1, pc=1.8), voll_(je(voll=5, pc=3)), 'seil', '#ffe8b8', zu=False) for _ in range(je(voll=12, pc=3))), M())
        a.teil(spinne(.062).r(0, 90, 0).t(.244, .203, 0).r(0, 95, 0), (0, .203, 0), Motion('starr', osc=24, osc_c=1, axis=(0, 1, 0), bob=.0025, bob_c=30))   # Höhlenspinne läuft auf der Rolle hin und her
    for v in (35, 155, 275):   # Lederbänder um beide Lagen
        P = [(.182, .012), (.182, .200), (.200, .214), (.286, .214), (.306, .198), (.308, .012)]; a += rohr(np.array([(x, y, 0) for x, y in P]), 1, 4, 'leder', '#7a4430', quer=np.array([(-.020, -.004), (.020, -.004), (.020, .004), (-.020, .004)]), runde=False, up=(0, 0, 1)).r(0, v, 0); a += (zug(.010, .034, .048, MESSING, 'metall', .9).t(.311, .115, 0).r(0, v, 0) if S.art == 'voll' else M())
def _spule(r0, r1, y0, y1, w, rs, seed):
    n = je(voll=44, pc=14, q=8, pcf=6, qf=5); t = np.linspace(0, 1, int(n * w) + 1); g = np.random.default_rng(seed); P = np.stack([np.cos(t * w * TAU) * (r0 + (r1 - r0) * t), y0 + (y1 - y0) * t, np.sin(t * w * TAU) * (r0 + (r1 - r0) * t)], 1); return seil(P, rs, SEILC, je(pc=5, q=3)) if nah() else rohr(P, rs, voll_(3), 'seil', SEILC, zu=False)


@modell('Leiter', 'Fahrte', 'Ausbau', 'EL_Leiter', stufen=2, ao=.12, note='Leiter mit eingezapften, abgetretenen Sprossen, Eisenbeschlägen und geflickter Sprosse; Seilende pendelt')
def leiter(a):
    for s in (-1, 1): a += kante((s * .245, 0, 0), (s * .225, 2.70, 0), .068, .066, HOLZ if s < 0 else HOLZ3, f=.010, krumm=.006 * s)
    n = 10 if not fern() else 5
    for i in range(n):
        y = .16 + 2.40 * i / (n - 1); b = .245 - .020 * y / 2.7; flick = i == 6 and not fern()
        a += stempel((-b - .030, y, 0), (b + .030, y + .004, 0), .020, .019, [HOLZ2, BLASS][i % 2] if not flick else ALTH, 8100 + i, .0, 'eiche' if not flick else 'altholz', 0, 0, n=je(voll=14, pc=6, q=4, pcf=3, qf=3), seg=je(voll=8, pc=1, q=1))
        if flick and nah(): a += tau((-.06, y, 0), (1, 0, 0), .020, 7, .008, 1); a += kante((-.18, y + .012, -.018), (.10, y - .010, -.018), .024, .016, BLASS, f=.003)
        if S.art == 'voll': a += bolzen([((s * (b + .034), y, 0), (s, 0, 0)) for s in (-1, 1)], .009, DUNKEL)
    if fern(): return
    for s in (-1, 1): a += sum((beschlag((s * (.245 - .02 * y / 2.7), y, 0), (-.02 * s, 2.7, 0), .068, .066, .055, EIS) for y in (.05, 1.36, 2.655)), M())
    p = (-.226, 2.62, -.04); a.teil(seil(spline([p, (p[0] - .01, 2.50, p[2] - .012), (p[0] + .012, 2.36, p[2] - .008), (p[0], 2.24, p[2] - .012)], 4), .008, SEILC, 4 if S.art == 'pc' else None), p, pendelt(5, 3, (0, 0, 1))) if S.art != 'q' else None; a += tau((-.2265, 2.60, 0), (0, 1, 0), .046, 4, .010, 2) if S.art == 'voll' else M()


@modell('Holzstapel', 'Grubenholz', 'Ausbau', 'EL_Holzstapel', stufen=2, ao=.35, note='Neun Stempel mit Rinde, Rissen und Jahresringen zwischen Pflöcken, Zurrkette')
def holzstapel(a):
    g = np.random.default_rng(82); r = .119; L = [(z, r + .02) for z in (-1.5, -.5, .5, 1.5)] + [(z, r + .02 + 1.70 * r) for z in (-1, 0, 1)] + [(z, r + .02 + 3.42 * r) for z in (-.52, .55)]
    for i, (k, y) in enumerate(L): z = k * 2.02 * r; e = g.uniform(-.045, .045); a += stempel((-1.225 + e, y, z), (1.225 + e, y + g.uniform(-.004, .004), z), r * g.uniform(.92, 1.0), r * g.uniform(.86, .96), [HOLZ, HOLZ3, HOLZ2][i % 3], 8200 + i, .006, risse=2, rinde=.55)
    for x in (-.78, .78):
        a += kante((x, .012, -.55), (x, .012, .55), .10, .05, DUNKEL, n=(0, 1, 0), f=.008)
        for s in (-1, 1): a += kante((x, 0, s * .545), (x, .47, s * .553), .075, .055, DUNKEL, n=(0, 0, 1), f=.009); a += (beschlag((x, .40, s * .551), (0, 1, 0), .075, .055, .04, EIS) if not fern() else M())
    if nah():
        k = je(voll=60, pc=15, q=8); t = np.linspace(-1, 1, k); y = .645 - .012 - .40 * np.abs(t) ** 2.4; P = np.stack([0 * t, y, t * .52], 1); a += seil(P, .015, SEILC, je(pc=5, q=3)); a += seil(P + [.045, 0, 0], .015, SEILC, 5) if S.art == 'voll' else M(); q = (.02, .60, .16); m = seil(spline([(.02, .628, .12), (.025, .60, .17), (.02, .52, .20), (.03, .44, .215)], 4), .012, SEILC, je(pc=5, q=3)); a.teil(m, (.02, .628, .12), pendelt(4, 3, (1, 0, .3)))


@modell('Balkenschutt', 'Balkenschutt', 'Ausbau', 'EL_Balkenschutt', stufen=2, ao=.3, note='Zersplitterte Stempel und Bohlen, verbogenes Eisen, Kohle und Steine')
def balkenschutt(a):
    K = dict(stoff='altholz', rc='#5a5048'); g = np.random.default_rng(83); B = [((-1.10, .12, -.28), (.55, .30, .30), .110, ALTH), ((-.45, .30, -1.02), (.18, .13, .70), .100, ALTH2), ((.98, .10, -.40), (-.62, .36, .34), .092, ALTH), ((-.85, .09, .62), (.75, .10, -.02), .088, MORSCH)]
    for i, (p, q, r, c) in enumerate(B[:je(voll=4, pc=4, q=4, pcf=3, qf=3)]): a += stempel(p, q, r, r * .92, c, 8300 + i, .012, risse=3, rinde=.6, splitter=(.18 + .1 * (i % 2), .30), **K)
    for i, (p, q, b, c) in enumerate((((-.20, .40, -.60), (.92, .10, .52), .17, ALTH2), ((-.92, .05, -.72), (.20, .06, -.94), .19, MORSCH), ((.30, .05, .52), (1.04, .16, -.30), .16, ALTH))[:je(voll=3, pc=3, q=2, pcf=1, qf=1)]): a += kante(p, q, b, .038, c, n=(0, 1, .15), f=.007, stoff='altholz')
    if fern(): return
    a += reif((-.62, .175, -.11), (1.65, .18, .58), .110, .055, '#9a7464'); a += reif((.45, .20, -.12), (-1.6, .26, .74), .093, .05, '#9a7464')
    if S.art != 'q': a += rohr(spline([(-.30, .02, .74), (-.12, .03, .70), (.05, .16, .66), (.12, .30, .52), (.05, .38, .40)], 5), 1, 4, 'eisen', '#a07866', .3, quer=np.array([(-.024, -.005), (.024, -.005), (.024, .005), (-.024, .005)]), runde=False)
    for i in range(je(voll=18, pc=5, q=2)): w, d = g.uniform(0, TAU), g.uniform(.4, .95); l = g.uniform(.10, .30); x, z = np.cos(w) * d, np.sin(w) * d * .9 - .15; v = g.uniform(0, TAU); a += stempel((x, .02, z), (x + np.cos(v) * l, .03 + g.uniform(0, .08), z + np.sin(v) * l), .016, .005, BLASS, 8340 + i, n=je(voll=6, pc=3, q=3), seg=1, **K)
    for i in range(je(voll=16, pc=5, q=1)): w, d = g.uniform(0, TAU), g.uniform(.3, .95); a += brocken_(A_(1, .75, .9) * g.uniform(.04, .09), 8370 + i, 7, [FELS2, KOHLE, NAVY][i % 3], stoff=['stein', 'kohle', 'stein'][i % 3]).r(0, g.uniform(0, 360), 0).t(np.cos(w) * d, .04, np.sin(w) * d * .9 - .15)
    if S.art != 'q': a.teil(kante((-.27, .425, -.19), (.27, .445, .17), .13, .030, BLASS, n=(0, 1, 0), f=.006, stoff='altholz'), (.02, .42, 0), pendelt(2.6, 2, (.55, 0, -.83)))   # lose Bohle wippt auf dem Haufen
    kruemel(a, [((.34, .25, .24), .23), ((-.34, .31, .20), .29), ((-.10, .30, -.42), .28), ((.62, .16, -.10), .14)][:je(voll=4, pc=2, q=0)], 83)


# ---------------------------------------------------------------- Pendelbeil
@modell('Pendelbeil', 'Pendelbeil', 'Fallen', 'pendels', ao=.12, boden=False, note='Drehpunkt = Ursprung, Stange 2.1 m, Mondklinge 1.24 m breit bei y −2.18; das Spiel schwingt das ganze Teil um Z. Kristallauge pulst, Kettchen baumelt')
def pendelbeil(a):
    a += achse(rund([(0, -.10), (.075, -.10), (.082, -.085), (.082, .085), (.075, .10), (0, .10)], (28, 12, 8), 'metall', MESSING, .9), (0, 0, 0), (0, 0, 1)); a += rohr([(0, -.05, 0), (0, -1.0, 0), (0, -2.02, 0)], .030, voll_(je(voll=20, pc=9, q=6, pcf=4, qf=4)), 'eisen', EIS, .45)
    # Klinge: Mond mit Hohlschliff
    k = je(voll=48, pc=20, q=12, pcf=8, qf=6); t = np.linspace(-1, 1, k + 1); x = .62 * np.sin(t * np.pi / 2); un = -2.125 - .345 * (1 - np.abs(t) ** 1.9) ** .75; ob = -2.125 - .135 * (1 - np.abs(t) ** 2.2) + .012 * np.cos(t * np.pi * 4) * (1 - np.abs(t)); sch = un + (ob - un) * .34; sch2 = un + (ob - un) * .40
    def streif_(y0, y1, z0, z1, c, st, g):
        out = M()
        for s in (-1, 1):
            P = np.concatenate([np.stack([x, y0, s * np.broadcast_to(z0, x.shape)], 1), np.stack([x, y1, s * np.broadcast_to(z1, x.shape)], 1)]); i = np.arange(k); F = np.vstack([np.stack([i, i + 1, i + k + 2], 1), np.stack([i, i + k + 2, i + k + 1], 1)]); fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); F = F if fn[:, 2].sum() * s > 0 else F[:, ::-1]; N = np.zeros_like(P); fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
            for q in range(3): np.add.at(N, F[:, q], fn)
            N = np.where(np.linalg.norm(N, axis=1, keepdims=True) < 1e-12, [0, 0, s], N); out = out + M(P, norm(N), uv(st, np.r_[x, x], np.r_[0 * x, 0 * x + STREIFEN[st][3] * .9], .2), None, np.full(len(P), g), F).f(c)
        return out
    d = .026; a += streif_(un, sch, 0.0, d * .82, '#eef6ff', 'metall', 1.0) + streif_(sch, sch2, d * .82, d, EIS2, 'eisen', .5) + streif_(sch2, ob, d, d, EIS, 'eisen', .5); P = np.concatenate([np.stack([x, ob, 0 * x - d], 1), np.stack([x, ob, 0 * x + d], 1)]); i = np.arange(k); F = np.vstack([np.stack([i, i + k + 1, i + k + 2], 1), np.stack([i, i + k + 2, i + 1], 1)]); fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); F = F if fn[:, 1].sum() > 0 else F[:, ::-1]; a += M(P, normalen(P, F), uv('eisen', np.r_[x, x], np.r_[0 * x, 0 * x + .05], .5), None, np.full(len(P), .4), F).f(EIS3)
    # Blatthalter mit Augen
    V = np.array([[-.30, -2.225], [-.12, -2.31], [.12, -2.31], [.30, -2.225], [.10, -2.10], [.060, -1.86], [-.060, -1.86], [-.10, -2.10]]); a += sum((platte(V, .022, .005 if S.art == 'voll' else 0, 'eisen', EIS2, .4).t(0, 0, d - .002).r(0, 0 if s > 0 else 180, 0) for s in (-1, 1)), M())
    if fern(): return
    a += bolzen([((x_, y_, s * (d + .020)), (0, 0, s)) for s in (-1, 1) for x_, y_ in ((-.21, -2.225), (.21, -2.225), (-.045, -1.92), (.045, -1.92), (-.11, -2.27), (.11, -2.27))], .018, MESSING, 'sechs')
    for y in (-.16, -.72, -1.28, -1.82): a += rund([(.029, -.035), (.044, -.030), (.050, 0), (.044, .030), (.029, .035)], (22, 9, 6), 'metall', MESSING, .9, 50).t(0, y, 0)
    a += welle((0, 0, -.15), (0, 0, .15), .032, STAHL, (16, 8, 5)); a += bolzen([((0, 0, s * .152), (0, 0, s)) for s in (-1, 1)], .040, MESSING, 'sechs')
    if S.art == 'voll': a += tau((0, -.44, 0), (0, 1, 0), .030, 9, .009, 3); a += sum((platte(np.array([[-.010, 0], [.010, 0], [.026, .085], [.006, .085]]) + [.055 * j - .012 * j, 0], .003, 0, 'metall', '#40485c', .4, unten=False).r(0, 0, -7 * j).t(.052 * j, -2.340 + .012 * abs(j), .024).r(0, 0 if s > 0 else 180, 0) for j in (-5, -4, 4, 5) for s in (-1, 1)), M())
    if nah():
        for s in (-1, 1): p = (0, -2.10, s * .048); a += achse(rund([(.048, 0), (.060, 0), (.060, .012), (.048, .016)], (24, 10, 7), 'metall', MESSING, .9), (0, -2.10, s * .044), (0, 0, s)); a.teil(raute3(.036, .088, 'gluehen', '#ff6a30').s_(1, 1, .55).t(*p), p, pulst(.08, 8))
        q = (0, -1.80, .055); a.teil(kette(0, -.16, *je(voll=(.050, .030, .0055), pc=(.062, .038, .007), q=(.085, .05, .010)), EIS3, 3).t(*q), q, pendelt(9, 5, (.4, 0, 1))) if S.art != 'q' else None


@modell('Pendel_Balken', 'Lagerbalken des Pendelbeils', 'Fallen', 'pendels', ao=.2, boden=False, note='Mitte im Ursprung, 2.8 × 0.22 × 0.24, Lagerschale mit Schmiertropfen')
def pendel_balken(a):
    a += kante((-1.40, 0, 0), (1.40, 0, 0), .22, .24, HOLZ3, f=.022, krumm=.006)
    if fern(): return
    a += sum((beschlag((x, 0, 0), (1, 0, 0), .22, .24, b, c, .012) for x, b, c in ((-1.30, .12, EIS2), (-.62, .05, EIS), (.62, .05, EIS), (1.30, .12, EIS2))), M()); a += zug(.42, .29, .27, EIS2, f=.012).t(0, 0, 0)
    for s in (-1, 1): a += achse(rund([(.045, 0), (.105, 0), (.112, .012), (.100, .030), (.045, .030)], (30, 13, 8), 'metall', MESSING, .9), (0, -.02, s * .134), (0, 0, s)); a += bolzen([((x, y, s * .136), (0, 0, s)) for x in (-.165, .165) for y in (-.10, .10)], .020, MESSING, 'sechs')
    for s in (-1, 1): a += tafel(.16, .15, .012, NAVY, MESSING, .045).t(s * .95, 0, .121)
    if nah(): p = (.05, -.150, .10); a.teil(dreh([(0, .02), (.006, .004), (.007, 0), (0, -.008)], voll_(je(voll=10, pc=5, q=4)), 'weiss', '#3a3028', hart=180).t(*p), p, Motion('tropfen', bob=.6, bob_c=3, smax=1.0))


# ---------------------------------------------------------------- Brücken und Böden
def _bohle(a, lx, bz, d, seed, form):   # die ganze Bohle federt als ein Teil; bei der gerissenen wippt die lose Hälfte stärker
    g = np.random.default_rng(seed); c = [HOLZ3, ALTH, HOLZ][form % 3]; st = 'altholz' if form % 3 == 1 else 'eiche'
    if form == 1 and not fern():   # der Länge nach gerissen
        a += kante((-lx / 2, 0, -bz * .24), (lx / 2, .002, -bz * .235), bz * .50, d, c, n=(0, 1, 0), f=.007, stoff=st); lose = kante((-lx / 2 + .03, -.002, bz * .26), (lx / 2 - .015, .004, bz * .255), bz * .47, d, ALTH2, n=(0, 1, 0), f=.007, stoff=st)
        if S.art == 'q': a += lose
        else: a.teil(lose, (0, 0, bz * .03), pendelt(1.7, 3, (1, 0, 0)))
        if S.art != 'q': a += sum((kante((x, d * .5 + .004, -bz * .34), (x + .02, d * .5 + .004, bz * .34), .03, .008, '#9a7464', n=(0, 1, 0), f=.002, stoff='eisen') for x in (-lx * .30, lx * .32)), M())
    else: a += kante((-lx / 2, 0, 0), (lx / 2, 0, 0), bz, d, c, n=(0, 1, 0), f=.008, stoff=st, krumm=.004)
    a += nagel([((s * (lx / 2 - .06 - .01 * k), d / 2, k * bz * .28), (0, 1, 0)) for s in (-1, 1) for k in (-1, 1)], .011, EIS2)
    if S.art == 'voll':
        for i in range(5): x, z = g.uniform(-lx * .4, lx * .4), g.uniform(-bz * .36, bz * .36); a += dreh([(.012, 0), (.009, .0016), (0, .0012)], 14, 'eiche', DUNKEL, hart=60).s_(1.7, 1, 1).t(x, d / 2, z)
@modell('Bruecke_Bohle_1', 'Brückenbohle 1', 'Brücken', 'pits', stufen=2, ao=.05, boden=False, note='1 × 0.05 × 0.24, Mitte im Ursprung')
def bohle1(a):
    _bohle(a, 1.0, .24, .05, 8501, 0)
    if nah(): _ganz(a, Motion('starr', osc=.8, osc_c=2, axis=(1, 0, 0), bob=.0015, bob_c=3)); kruemel(a, [((.21, -.03, .07), .5)], 85)
@modell('Bruecke_Bohle_2', 'Brückenbohle 2', 'Brücken', 'pits', stufen=2, ao=.05, boden=False, note='Der Länge nach gerissen und mit Eisen geklammert')
def bohle2(a):
    _bohle(a, 1.0, .24, .05, 8502, 1); L = a.teile; a.teile = []
    if nah(): _ganz(a, Motion('starr', osc=.6, osc_c=2, axis=(1, 0, 0), bob=.0015, bob_c=3))
    a.teile = a.teile + L
@modell('Boden_Bohle', 'Morsche Bohle', 'Brücken', 'pits', stufen=2, ao=.05, boden=False, note='1.6 × 0.045 × 0.24, Mitte im Ursprung; liegt über dem Schacht und fällt einzeln')
def boden_bohle(a):
    g = np.random.default_rng(8503); a += kante((-.80, 0, 0), (.80, 0, 0), .235, .045, ALTH2, n=(0, 1, 0), f=.007, stoff='altholz', krumm=.006)
    if fern(): return
    a += nagel([((s * .73, .0225, k * .07), (0, 1, 0)) for s in (-1, 1) for k in (-1, 1)], .011, '#9a7464')
    if S.art != 'q': a += sum((kante((x, .024, z), (x + l, .024, z + g.uniform(-.012, .012)), .008, .004, '#3a2c24', n=(0, 1, 0), f=0, stoff='altholz') for x, z, l in ((-.70, .03, .52), (.06, -.05, .62), (-.20, .08, .30))), M()); a += schwamm(None, (.42, .024, .06), (0, 0, 1), 3, .032, 5)
    _ganz(a, Gleichtakt('starr', osc=1.1, osc_c=3, axis=(1, 0, 0), bob=.002, bob_c=2)); kruemel(a, [((-.35, -.03, .05), .8), ((.30, -.03, -.06), 1.1)], 86)   # wirft das Spiel die Bohle ab, darf der Takt nicht springen


@modell('Bruecke_Bock', 'Stützbock', 'Brücken', 'pits', stufen=2, ao=.3, boden=False, note='2.4 breit, von y 0 bis −7: Beine, Holm, Kreuzstreben in drei Feldern, Eisenlaschen; ein Seilende hängt herab')
def bruecke_bock(a):
    ob, un = .55, 1.10; bx = lambda y: ob + (un - ob) * (-y / 7)
    for s in (-1, 1): a += stempel((s * bx(-.2), -.22, 0), (s * bx(-7), -7.0, 0), .100, .112, HOLZ3, 8600 + s, .02, risse=2, seg=je(voll=60, pc=6, q=2)); a += quader(.40, .10, .40, 'stein', .02, 0, FELS2).t(s * un, -6.95, 0) if not fern() else M()
    a += kante((-1.20, -.11, 0), (1.20, -.11, 0), .22, .22, HOLZ, f=.022); F = (-.9, -2.9, -4.9, -6.7)
    for i in range(3):
        y0, y1 = F[i], F[i + 1]; a += kante((-bx(y0) - .12, y0, .09), (bx(y0) + .12, y0, .09), .14, .07, HOLZ2, f=.012)
        a += kante((-bx(y0), y0 - .10, -.09), (bx(y1), y1 + .10, -.09), .12, .06, HOLZ3, f=.010) if not fern() or i < 3 else M()
        if not fern(): a += kante((bx(y0), y0 - .10, -.155), (-bx(y1), y1 + .10, -.155), .12, .06, DUNKEL, f=.010); a += bolzen([((s * bx(y0), y0, .128), (0, 0, 1)) for s in (-1, 1)] + [((s * .5 * (bx(y0) - bx(y1)) * 0, (y0 + y1) / 2, -.187), (0, 0, -1)) for s in (1,)], .026, EIS3, 'sechs')
    if fern(): return
    for s in (-1, 1): a += reif((s * bx(-.42), -.42, 0), (s * .55, -7, 0), .102, .07, EIS) + reif((s * bx(-6.6), -6.6, 0), (s * .55, -7, 0), .112, .08, EIS); a += zug(.10, .34, .014, EIS2, ax=1).t(s * bx(-.2), -.24, .118); a += bolzen([((s * bx(-.2), y, .126), (0, 0, 1)) for y in (-.12, -.34)], .020, MESSING, 'sechs')
    if nah(): p = (.30, -.92, .14); a += tau((.30, -.90, .09), (1, 0, 0), .080, 4, .013, 2); a.teil(seil(spline([p, (.31, -1.25, .15), (.29, -1.62, .14), (.31, -1.95, .15)], 4), .013, SEILC, je(pc=5, q=3)), p, pendelt(4, 2, (.4, 0, 1)))

"""Formen der Zauberstäbe (Maßstab 8:1, Achse +y): Griffwicklungen, Zierringe, Edelsteine, Fassungen, Ranken, Lichtflächen."""
from stabbau import stab, qa
from hilfe import *
from natur import bluete
from bau import M, MATS
SPITZE, ENDE = 2.544, -.736          # äußerste Lagen im Baumaß
G1, G2 = -.46, .34                   # Griff von … bis …
GO, GO2 = '#f8d070', '#c8923c'
SCH, KU, BR = '#2a2632', '#d8854a', '#c89048'   # Schwarzstahl, Kupfer, Bronze


def gl(m, g=.5): m = m.kopie(); m.G = np.full(len(m.P), float(g)); return m       # Glanz: 1 = Metall, um 0.5 = Lack, Stein, Horn
def me(m, c=GO): return m.f(c, 1.0)
def kurve(pf, n=None): return spline([tuple(p) for p in pf], n or je(voll=7, pc=5, q=3))
def helix(y0, y1, R, um, n=None, ph=0.0, rechts=1):
    """Schraubenlinie um die Achse; R: Zahl oder fn(y)."""
    n = n or max(8, int(abs(um) * je(voll=30, pc=20, q=11))); t = np.linspace(0, 1, n + 1); y = y0 + (y1 - y0) * t; r = np.array([R(q) if callable(R) else R for q in y]); a = TAU * (ph + rechts * um * t); return np.stack([np.cos(a) * r, y, np.sin(a) * r], 1)
def rad(prof):
    """Halbmesser aus Profilpunkten [(r, y)] als Funktion der Höhe."""
    A = np.array(sorted([(q[1], q[0]) for q in prof])); return lambda y: float(np.interp(y, A[:, 0], A[:, 1]))


def schaft(prof, stoff='eiche', c='#ffffff', n=40, mod=None, g=0.0, fein=4, **k): return dreh(spline([tuple(p) for p in prof], je(voll=fein, pc=max(2, fein - 1), q=1)), n, stoff, c, g, mod=mod, hart=60, **k)


def wickel(y0, y1, R, b=.075, d=.016, stoff='leder', c='#5a3a26', rechts=1, naht=None, luecke=.97, g=0.0):
    """Lederband in Schrauben um den Griff, leicht gewölbt und überlappend; naht = Farbe der Ziernaht."""
    um = (y1 - y0) / (b * luecke); h = b / 2; q = [(-d, -h), (d * .55, -h), (d * 1.0, -h * .62), (d * 1.18, 0), (d * 1.0, h * .62), (d * .55, h), (-d, h)] if S.art != 'q' else [(-d, -h), (d, -h * .7), (d, h * .7), (-d, h)]
    RR = (lambda y: R(y) + d * .5) if callable(R) else (lambda y: R + d * .5); m = rohr(helix(y0 - h * .7, y1 + h * .7, RR, um + 1.4, rechts=rechts), 1.0, stoff=stoff, c=c, quer=q, up=(0, 1, 0), runde=S.art != 'q', g=g)
    if naht and S.art != 'q': m = m + rohr(helix(y0 - h * .2, y1 + h * 1.2, (lambda y: RR(y) + d * .9), um + 1.4, rechts=rechts), .0052, 5, 'seil', naht)
    return m
def kreuzband(y0, y1, R, um=2.0, r=.011, stoff='seil', c='#d8c090', n=8, g=0.0, zwei=True, ph=0.0):
    f = (lambda y: R(y) + r * .6) if callable(R) else R + r * .6; m = M()
    for s in ((1, -1) if zwei else (1,)):
        for k in (0, .5): m = m + rohr(helix(y0, y1, f, um, ph=ph + k, rechts=s), r, n, stoff, c, g)
    return m


def ringg(y, R, b=.020, h=.026, c=GO, n=44, art='rund', stoff='metall', g=1.0):
    """Zierring: rund, perl (Perlstab zwischen Stegen), kordel, zacken, stufe."""
    q = profil(b, h, .35)
    if art == 'rund': return me(reif(R + b * .4, q, n, stoff, c, fl=True), c) if stoff == 'metall' else gl(reif(R + b * .4, q, n, stoff, c, fl=True), g)
    if art == 'stufe': return me(reif(R + b * .3, [(-b, -h), (b * .5, -h), (b * .9, -h * .55), (b * .9, -h * .2), (b * 1.5, 0), (b * .9, h * .2), (b * .9, h * .55), (b * .5, h), (-b, h)], n, stoff, c), c)
    if art == 'kordel':
        if S.art == 'q': um = max(4, round(TAU * R / (b * 10))); a = np.linspace(0, TAU, um * 6 + 1); w = np.linspace(0, TAU, 7)[:-1]; return me(rohr(np.stack([np.cos(a) * (R + b * .7), 0 * a + y, np.sin(a) * (R + b * .7)], 1), 1.0, stoff=stoff, c=c, quer=np.stack([np.cos(w), .62 * np.sin(w)], 1) * b * 1.12, dreh_=um, up=(0, 1, 0)), c)
        um = max(5, round(TAU * R / (b * 6.4))); m = M()   # drei Stränge, umeinander geschlagen
        for s in range(3): a = np.linspace(0, TAU, um * je(voll=9, pc=7) + 1); f = a * um + s * TAU / 3; m = m + rohr(np.stack([np.cos(a) * (R + b * .7 + np.cos(f) * b * .52), y + np.sin(f) * b * .60, np.sin(a) * (R + b * .7 + np.cos(f) * b * .52)], 1), b * .62, je(voll=8, pc=6) / S.q, stoff, c)
        return me(m, c)
    if art == 'perl':
        k = max(8, int(TAU * R / (h * 1.5) * je(voll=1, pc=1, q=.5))); m = reif(R + b * .1, q, n, stoff, c, fl=True).t(0, h * 1.35, 0).s_(1) + reif(R + b * .1, q, n, stoff, c, fl=True).t(0, -h * 1.35, 0); m = m.mat(np.diag([1, .62, 1])) + sum(kugel(h * .66 * (1 if S.art != 'q' else 1.7), 10, stoff, c).t(np.cos(i * TAU / k) * (R + b * .75), 0, np.sin(i * TAU / k) * (R + b * .75)) for i in range(k)); return me(m, c)
    if art == 'zacken':
        k = max(8, int(TAU * R / (h * 2.2))); return me(sum(platte([(-h * .8, 0), (h * .8, 0), (h * .5, h * 1.2), (0, h * 2.4), (-h * .5, h * 1.2)], b * .8, b * .2, stoff, c, woelb=b * .5, unten=False).t(0, 0, R).r(0, i * 360 / k, 0) for i in range(k)) + reif(R + b * .2, q, n, stoff, c, fl=True), c)
def ringe(y, R, *a, **k): return ringg(0 if k.get('art') != 'kordel' else 0, R, *a, **k).t(0, y, 0)
def zierband(y0, y1, R0, R1=None, c=GO, stoff='zier', wdh=1.0, rand=.014, n=48, bauch=0.0, randc=None):
    """Graviertes Band um den Schaft mit Randstegen."""
    R1 = R0 if R1 is None else R1; t = np.linspace(0, 1, 5 if bauch else 2); m = dreh([(R0 + (R1 - R0) * q + bauch * np.sin(q * np.pi), y0 + (y1 - y0) * q) for q in t], n, stoff, c, band=wdh, hart=60)
    return me(m, c) + ringe(y0, R0, rand * .8, rand, randc or c) + ringe(y1, R1, rand * .8, rand, randc or c)


def facetten(R, n, c0, c1, stoff='kristall', mat='leucht', seed=1, streu=.16, g=0.0, um=0.0):
    """Geschliffener Stein: R = [(Halbmesser, Höhe, Versatz in halben Teilungen)], unten und oben Spitze oder Tafel; harte Flächen, jede mit eigenem Ton."""
    z = np.random.default_rng(seed); L = []
    for r, y, v in R: a = (np.arange(n) + v * .5) * TAU / n + um; L.append(np.stack([np.cos(a) * r, np.full(n, y), np.sin(a) * r], 1))
    T = []
    for i in range(len(L) - 1):
        A, B = L[i], L[i + 1]; dv = R[i + 1][2] - R[i][2]
        for j in range(n):
            k = (j + 1) % n
            if dv == 0: T += [(A[j], B[j], B[k], 1), (A[j], B[k], A[k], 0)]
            elif dv > 0: T += [(A[j], B[j], A[k], 1), (A[k], B[j], B[k], 1)]
            else: T += [(A[j], B[j], B[k], 1), (A[j], B[k], A[k], 1)] if dv == 0 else [(B[j], A[k - 1 if False else j], B[k], -1), (A[j], A[k], B[k], -1)]
    for e, A in ((0, L[0]), (-1, L[-1])):
        if R[e][0] > 1e-5: m = A.mean(0); T += [(A[j], A[(j + 1) % n], m, 1) for j in range(n)]
    P = np.array([t[:3] for t in T], float); fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); l = np.linalg.norm(fn, axis=1); ok = l > 1e-10; P, fn = P[ok], fn[ok] / l[ok][:, None]; mi = P.mean(1); ym = np.mean([q[1] for q in R]); o = np.zeros_like(mi); o[:, 1] = ym + (mi[:, 1] - ym) * .97; um_ = np.einsum('ij,ij->i', fn, mi - o) < 0; P[um_] = P[um_][:, ::-1]; fn[um_] *= -1
    y = P[..., 1].ravel(); w = (y - y.min()) / max(1e-9, np.ptp(y)); ton = np.repeat(z.uniform(1 - streu, 1 + streu, len(P)) * (.78 + .30 * np.clip(fn @ norm(np.array([.35, .75, .55])), -.4, 1)), 3); C = misch(c0, c1, w) * ton[:, None]; Q = P.reshape(-1, 3)
    m = M(Q, np.repeat(fn, 3, 0), uv(stoff, Q[:, 1] * .8 + np.repeat(z.uniform(0, 2, len(P)), 3), Q[:, 0] * .7 + Q[:, 2] * .7 + .5), None, None, np.arange(len(Q)).reshape(-1, 3)).stoff(mat); m.C = np.clip(C, 0, 1.5); m.G = np.full(len(Q), g); return m
def tropfenstein(r, h, n=8, c=('#7a3ae0', '#f0d8ff'), seed=1, **k):
    """Aufrechter Edelstein (Spitze oben und unten) mit drei Facettenreihen."""
    return facetten([(0, -h * .5, 0), (r * .62, -h * .26, 0), (r, -h * .04, 1), (r * .90, h * .12, 2), (r * .52, h * .32, 3), (0, h * .5, 3)] if S.art != 'q' else [(0, -h * .5, 0), (r, -h * .02, 0), (r * .6, h * .28, 1), (0, h * .5, 1)], n, c[0], c[1], seed=seed, **k)
def brillant(r, n=10, c=('#c8203a', '#ff9aa8'), seed=1, tief=.62, hoch=.34, **k): return facetten([(0, -r * tief, 0), (r, 0, 0), (r * .98, r * .06, 0), (r * .80, r * hoch * .7, 1), (r * .52, r * hoch, 1)], n, c[0], c[1], seed=seed, **k)
def auge_stein(p, d, r, c=('#c8203a', '#ff9aa8'), fass=GO, n=10, seed=1, mat='leucht', g=0.0):
    """Gefasster Stein auf einer Oberfläche (Ort p, Normale d)."""
    m = brillant(r, n, c, seed, tief=.3, mat=mat, g=g).t(0, r * .16, 0) + me(reif(r * 1.10, profil(r * .20, r * .22, .4), 24, 'metall', fass, fl=True), fass)
    if S.art == 'voll': m = m + me(sum(kugel(r * .16, 8, 'metall', fass).t(np.cos(i * TAU / 4 + .78) * r * 1.02, r * .24, np.sin(i * TAU / 4 + .78) * r * 1.02) for i in range(4)), fass)
    return setz(m, p, d)
def runenreihe(y0, y1, R, namen, h=.085, r=.0062, c='#c89aff', ph=0.0, seiten=1, mat='leucht'):
    """Runen untereinander in den Schaft graviert (glühen und werden beim Zeichnen vom Griff zur Spitze heller)."""
    m = M(); Y = np.linspace(y0, y1, len(namen))
    for s in range(seiten):
        for y, n in zip(Y, namen[s:] + namen[:s]): m = m + rune(n, h, r, c, mat).t(0, y, (R(y) if callable(R) else R) - r * .30).r(0, ph + s * 360 / seiten, 0)
    return m
def knauf(y, R, c=GO, n=36, h=.11, stoff='metall', stein=None, g=1.0):
    """Knauf am Griffende (von y nach unten), optional mit Stein."""
    m = dreh(spline([(R * .82, y), (R * 1.14, y - h * .22), (R * 1.22, y - h * .50), (R * .98, y - h * .78), (R * .50, y - h * .98), (0, y - h * 1.02)][::-1], je(voll=4, pc=3, q=1)), n, stoff, c, hart=60); m = me(m, c) if g >= 1 else gl(m, g)
    return m + (auge_stein((0, y - h * .96, 0), (0, -1, 0), R * .52, stein, c, 10) if stein else M())


# ------------------------------------------------------------------ Lichtflächen (Stoff „licht“): U = 2 * Art + Laufweg, V = quer
FLAMME, BAND, BLITZ, SCHEIN, FADEN = 0, 1, 2, 3, 4
def lichtnetz(P, u, v, c, art, N=None):
    nu, nv = P.shape[:2]; from bau import _gitter; F = _gitter(nu, nv); m = M(P.reshape(-1, 3), np.tile([0, 0, 1.0], (nu * nv, 1)) if N is None else N.reshape(-1, 3), np.stack([2 * art + .002 + .996 * np.clip(u, 0, 1), v], -1).reshape(-1, 2), None, None, F).stoff('licht'); c = np.asarray(lin(c) if isinstance(c, str) else c, float); m.C = np.broadcast_to(c, (nu, nv, 3)).reshape(-1, 3).copy(); return m
def lichtband(pfad, b, c, art=BAND, quer=(0, 1, 0), nu=None, wellen=0):
    """Band entlang pfad, Breite b (Zahl oder fn(t)), liegt in Richtung quer."""
    A = np.asarray(pfad, float); t = np.linspace(0, 1, len(A)); T = norm(np.gradient(A, axis=0)); Q = np.broadcast_to(np.asarray(quer, float), A.shape); Q = norm(Q - T * (Q * T).sum(1, keepdims=True)); w = np.array([b(q) if callable(b) else b for q in t]); nv = je(voll=5, pc=3, q=2); v = np.linspace(0, 1, nv); P = A[:, None] + Q[:, None] * ((v[None] - .5) * w[:, None])[..., None]; U, V_ = np.meshgrid(t, v, indexing='ij'); return lichtnetz(P, U, V_, c, art)
def flammen(p, d, l, b, c, n=2, bieg=0.0, seed=1):
    """Flammenzunge aus n gekreuzten Flächen, von p in Richtung d."""
    R, o = achse(p, d); g = np.random.default_rng(seed); w0 = g.uniform(0, np.pi); k = je(voll=9, pc=7, q=4); t = np.linspace(0, 1, k); m = M()
    for i in range(je(voll=n, pc=n, q=max(1, n - 1))): w = w0 + i * np.pi / n; m = m + lichtband(np.stack([bieg * t ** 2, l * t, 0 * t], 1), lambda q: b * (.35 + 1.3 * np.sqrt(max(0, q)) * (1 - q) + .25 * (1 - q)), c, FLAMME, (np.cos(w), 0, np.sin(w)))
    m = m.mat(R); m.P = m.P + o; return m
def schein(p, r, c, d=(0, 1, 0)):
    """Lichtscheibe quer zu d."""
    k = je(voll=20, pc=14, q=9); a = np.linspace(0, TAU, k + 1); q = np.array([0, .5, 1.0]); P = np.stack([np.outer(np.cos(a), q) * r, 0 * np.outer(a, q), np.outer(np.sin(a), q) * r], -1); m = lichtnetz(P, np.outer(a / TAU, np.ones(3)), np.outer(np.ones(k + 1), q), c, SCHEIN); return setz(m, p, d)
def blitz(p, q, b=.05, c='#fff0a0', seed=1, zick=.16, n=7):
    """Gezackter Lichtbogen von p nach q aus zwei gekreuzten Bändern."""
    g = np.random.default_rng(seed); p, q = np.asarray(p, float), np.asarray(q, float); t = np.linspace(0, 1, n); l = np.linalg.norm(q - p); A = p + (q - p) * t[:, None]; A[1:-1] += g.normal(0, zick * l / 2, (n - 2, 3)); A = np.repeat(A, 2, 0)[1:-1] if False else A; d = norm(q - p); x = norm(np.cross(d, [.3, .5, .8])); return lichtband(A, b, c, BLITZ, x) + lichtband(A, b, c, BLITZ, np.cross(d, x))


# ------------------------------------------------------------------ Pflanzliches und Ranken
def ranke(y0, y1, R, um, r0, r1, stoff='rinde', c='#4a3424', ph=0.0, rechts=1, n=10, rille=.10, seed=1, mat='atlas', wob=.0, punkte=None):
    f = (lambda y: R(y) + r0 * .55) if callable(R) else R + r0 * .55; P = helix(y0, y1, f, um, n=punkte or max(8, int(um * je(voll=16, pc=11, q=7))), ph=ph, rechts=rechts); g = np.random.default_rng(seed); P[1:-1] += g.normal(0, wob, (len(P) - 2, 3)) if wob else 0; k = len(P); m = stamm(P, [r0 + (r1 - r0) * t for t in np.linspace(0, 1, k)], n, stoff, '#ffffff', rille=rille, seed=seed, seg=je(voll=3, pc=2, q=1), dunkel=1.0, mat=mat); m.C = np.clip(m.C / max(1e-6, m.C.mean()) * lin(c), 0, 1.3); return m, P
def blatt(p, l, o, la, br, c=('#2f6a2a', '#a8d850'), form='oval', dick=.0, haeng=.22, falz=.16, seed=1, fein=None):
    """Ein einzelnes Blatt (beidseitig) mit Mittelrippe."""
    p, l, o = np.atleast_2d(np.asarray(p, float)), np.atleast_2d(np.asarray(l, float)), np.atleast_2d(np.asarray(o, float)); k = len(p); g = np.random.default_rng(seed); C = misch(c[0], c[1], g.uniform(.35, .75, k)); m = blaetter(p, l, o, la, br, C, form, je(voll=3, pc=2, q=1) if fein is None else fein, 'blatt', 'atlas', weich=.25, falz=falz, haeng=haeng, verl=(.62, 1.30), r=g); return beidseits(m)
def beidseits(m, d=.004):
    """Rückseite mit eigener Normale, einen Hauch versetzt (für Blätter und Federn, die der Shader einseitig zeichnet)."""
    r = m.kopie(); r.P = r.P - m.N * d; r.N = -r.N; r.F = r.F[:, ::-1]; r.C = r.C * .72; return m + r
def rosenblatt(b, h, tief, c0, c1, roll=.5, dick=.010, nu=12, nv=12, wel=.0, seed=1, stoff='bluete'):
    """Freies, gewölbtes Blütenblatt: steht vom Ursprung nach +y, Innenseite nach +z, der runde obere Rand rollt nach -z aus."""
    g = np.random.default_rng(seed); ph = g.uniform(0, 6)
    def fn(u, v): x = (u - .5) * 2; br = (.22 + .78 * np.sin(np.pi * .5 * np.clip(v / .62, 0, 1)) ** 1.2) * (1 - .10 * np.clip(v - .7, 0, 1) * 3); vv = v * (1 - .20 * np.abs(x) ** 2.6); lip = np.clip(vv - .68, 0, 1) / .32; y = h * (vv - .10 * roll * lip ** 2); z = tief * (-np.sin(np.pi * np.clip(vv * .75, 0, 1)) + 1.1 * (x * br) ** 2 * (.4 + .6 * np.sin(np.pi * vv * .8))) - roll * h * .30 * lip ** 1.8 + wel * np.sin(x * 5 + ph) * v ** 3; return np.stack([x * b / 2 * br, y, z], -1)
    return _bluetenhaut(fn, nu, nv, c0, c1, dick, stoff, g)
def _bluetenhaut(fn, nu, nv, c0, c1, dick, stoff, g):
    y0, hs, lu, hv = STREIFEN[stoff]; feld = g.integers(0, 8)
    m = flaeche(fn, nu / S.q, nv / S.q, stoff, None, dick=dick, beid=True, uvfn=lambda u, v: np.stack([(feld + .04 + .92 * v) / 8, (y0 + 1.5 + u * (hs - 3)) / 2048], -1), col=lambda u, v: misch(c0, c1, np.clip(v ** 1.3 * (.82 + .5 * np.abs(u - .5)), 0, 1).ravel()).reshape(*u.shape, 3)); return m
def kelchblatt(w, y0, h, R, span, c0, c1, roll=.5, auf_=0.0, sp=.09, dick=.008, nu=12, nv=12, seed=1, stoff='bluete', wel=.012):
    """Blütenblatt, das sich um die Achse der Blüte legt (Mitte beim Winkel w). R(v): Halbmesser des Kelchs über die Höhe; eine Seite liegt außen, die andere
    innen (sp), so greifen die Blätter ineinander; roll: Rand rollt nach außen."""
    g = np.random.default_rng(seed); ph = g.uniform(0, 6)
    def fn(u, v): x = (u - .5) * 2; br = .34 + .66 * np.sin(np.pi * .5 * np.clip(v / .55, 0, 1)); vv = v * (1 - .24 * np.abs(x) ** 2.4 - .02 * np.cos(x * 7 + ph)); lip = np.clip(vv - .66, 0, 1) / .34; r = R(vv) * (1 + sp * x) + roll * h * .34 * lip ** 1.7 * (1 - .25 * x * x) + auf_ * h * vv ** 1.5 + wel * np.sin(x * 4.5 + ph) * vv ** 3; a = w + x * span * .5 * br * (1 - .10 * lip); y = y0 + h * (vv - .20 * roll * lip ** 2.2); return np.stack([np.cos(a) * r, y, np.sin(a) * r], -1)
    return _bluetenhaut(fn, nu, nv, c0, c1, dick, stoff, g)
def feder(p, d, o, l, b, c=('#c02010', '#ffb030'), kiel='#f8d890', bieg=.18, n=None, schlitz=5, seed=1, stoff='fahne', bind=0, bf='#5a3218'):
    """Echte Feder: Kiel und zwei Fahnen mit Einschnitten, leicht gebogen; d = Richtung, o = Oberseite."""
    n = n or je(voll=22, pc=13, q=6); g = np.random.default_rng(seed); t = np.linspace(0, 1, n + 1); R = np.stack([norm(np.cross(np.asarray(d, float), np.asarray(o, float))), norm(np.asarray(d, float)), norm(np.asarray(o, float) - norm(np.asarray(d, float)) * (np.asarray(o, float) @ norm(np.asarray(d, float))))], 1); y0, hs, lu, hv = STREIFEN[stoff]; m = M(); u0 = g.uniform()
    def zz(t): return -bieg * l * t ** 2
    ks = set(g.choice(np.arange(3, n), min(schlitz, max(0, n - 4)), replace=False)) if S.art != 'q' and schlitz else set()
    for s in (1, -1):
        w = b / 2 * np.sin(np.pi * np.clip(t, 0, 1) ** .55 * .97 + .02) ** .72 * (1 if s > 0 else .82); w[0] = b * .06; w[-1] = b * .04; k = 4 if S.art != 'q' else 2; v = np.linspace(0, 1, k); auf_ = .30 * l / n * 2.2; X = s * w[:, None] * v[None]; ein = np.array([.78 if i in ks else 1.0 for i in range(n + 1)])[:, None]; X = X * np.where(v[None] > .5, ein, 1); Y = l * t[:, None] + v[None] * (b * .34) * (1 - t[:, None]) - (1 - ein) * .15 * l / n; Z = zz(t)[:, None] + -.10 * b * v[None] ** 2 + 0 * Y
        Q = np.stack([X, Y, Z], -1); du, dv = np.gradient(Q, axis=0), np.gradient(Q, axis=1); N = np.cross(dv, du) * s; N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9); N = np.where(N[..., 2:] < 0, -N, N); U = np.stack([u0 + Y / lu, (y0 + 2 + np.clip(.5 + .5 * v[None] * np.ones_like(X), 0, 1) * (hs - 4)) / 2048], -1); C = misch(c[0], c[1], np.clip(t[:, None] * .9 + .18 * v[None], 0, 1).ravel()) * (1 + .10 * np.sin(np.arange(n + 1) * 2.1 + seed)[:, None] * np.ones((1, k))).reshape(-1, 1)
        from bau import _gitter; F = _gitter(n + 1, k); q = M(Q.reshape(-1, 3), N.reshape(-1, 3), U.reshape(-1, 2), None, None, F); tt = (np.repeat(t, k) + np.tile(v, n + 1) * -.06); bd = np.clip(np.sin(tt * bind * TAU) * 3 - .6, 0, 1)[:, None] * .8 if bind else 0; q.C = np.clip(C * (1 - bd) + lin(bf) * bd, 0, 1.3); fn = np.cross(q.P[F[:, 1]] - q.P[F[:, 0]], q.P[F[:, 2]] - q.P[F[:, 0]]); q.F = F if (fn * q.N[F[:, 0]]).sum() > 0 else F[:, ::-1]; m = m + q
    m = beidseits(m, b * .012) + rohr(np.stack([0 * t, l * t * 1.0, zz(t) + b * .012], 1), lambda q: b * .040 * (1 - .82 * q), je(voll=6, pc=5, q=3), 'horn', kiel); m = m.mat(R); m.P = m.P + np.asarray(p, float); return m

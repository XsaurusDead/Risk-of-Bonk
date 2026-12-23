"""Kern der Zauberbilder: kleine Welten hinter einem Rahmen, ein Netz je Bild.
Maße in Metern, Bildmitte im Ursprung, Betrachter vor +Z, die Welt liegt bei z < 0, der Rahmen bei z >= 0.
Szene.dazu(netz, teil, art, p, q) sammelt Stücke, Szene.teil() legt bewegte Teile an (Bewegung als Daten, gelesen von zauberbilder.js und hier für die Einzeldateien)."""
import sys, os, json, struct, re
import numpy as np
sys.path[:0] = ['/home/user/Risk-of-Bonk/mondschloss/Quelle', '/home/user/Risk-of-Bonk/stages/werkstatt']
import bau
from bau import M, S, lin, quader, dreh, rohr, platte, spline, flaeche, normalen, kreis2d, stern2d, raute2d, mond2d, recht2d, TAU, rot
from skimage.measure import marching_cubes
from scipy.spatial import cKDTree
import fast_simplification as fs
R = np.random.default_rng(7)
SCHNELL = 'ZB_SCHNELL' in os.environ   # grobe Vorschau für die Arbeit am Modell
class L:   # Fassung, für die gerade gebaut wird
    stufe = 'voll'
def setze(stufe): L.stufe = stufe; S.q = dict(voll=1.0, pc=0.6, q=0.3)[stufe]; S.rng = np.random.default_rng(3)
def je(voll, pc, q): return dict(voll=voll, pc=pc, q=q)[L.stufe]
def fk(): return je(1.0, .6, .34)   # Faktor für Unterteilungen
# Arten im Shader (zauberbilder.js): Welt 0–9, 13 · Rahmen 10–12, 14
FEST, GLUT, FLUSS, FAHNE, RAUCH, FUNKE, FENSTER, WIND, LINIE, STERN, GOLD, KRISTALL, STAUB, HIMMEL, LACK, MAUER, SCHINDEL, HOLZ = range(18)
V = lambda *a: np.array(a, float)


# ---------------------------------------------------------------- weiche Körper aus verschmolzenen Formen
class Ton:
    """Knetmasse: Eier und Kapseln weich verschmelzen, abziehen, färben, als Netz ausgeben."""
    def __init__(s, k=0.02): s.k = k; s.L = []
    def ei(s, c, r, farbe='#ffffff', k=None, dreh=(0, 0, 0), minus=False): r = np.broadcast_to(np.asarray(r, float), 3); s.L.append(('e', V(*c), r, rot(*dreh), lin(farbe), s.k if k is None else k, minus)); return s
    def kap(s, a, b, ra, rb=None, farbe='#ffffff', k=None, minus=False): s.L.append(('k', V(*a), V(*b), (ra, ra if rb is None else rb), lin(farbe), s.k if k is None else k, minus)); return s
    def kette(s, pts, rad, farbe='#ffffff', k=None):
        for i in range(len(pts) - 1): s.kap(pts[i], pts[i + 1], rad[i], rad[i + 1], farbe, k)
        return s
    def kasten(s, c, h, farbe='#ffffff', rund=0.01, k=None, dreh=(0, 0, 0), minus=False): s.L.append(('q', V(*c), V(*h), rot(*dreh), lin(farbe), s.k if k is None else k, minus, rund)); return s
    def _d(s, e, P):
        if e[0] == 'e': q = (P - e[1]) @ e[3]; r = e[2]; k0 = np.linalg.norm(q / r, axis=-1); k1 = np.linalg.norm(q / (r * r), axis=-1); return k0 * (k0 - 1) / np.maximum(k1, 1e-9)
        if e[0] == 'q': q = np.abs((P - e[1]) @ e[3]) - e[2] + e[7]; return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - e[7]
        a, b, (ra, rb) = e[1:4]; ab = b - a; t = np.clip(((P - a) @ ab) / max(ab @ ab, 1e-12), 0, 1); return np.linalg.norm(P - a - t[..., None] * ab, axis=-1) - (ra + (rb - ra) * t)
    def wert(s, P, farbe=False):
        d = None; C = None
        for e in s.L:
            x = s._d(e, P); k = max(e[5], 1e-5)
            if d is None: d = x; C = np.broadcast_to(e[4], P.shape).copy() if farbe else None; continue
            if e[6]: h = np.clip(0.5 - 0.5 * (d + x) / k, 0, 1); d = d * (1 - h) - x * h + k * h * (1 - h)
            else: h = np.clip(0.5 + 0.5 * (d - x) / k, 0, 1); d = d * (1 - h) + x * h - k * h * (1 - h)
            if farbe: hh = np.clip((h - 0.5) * 2.2 + 0.5, 0, 1)[..., None]; C = C * (1 - hh) + e[4] * hh
        return (d, C) if farbe else d
    def netz(s, fein=0.006, ziel=None, rauh=None, rand=None):
        import hashlib, pickle as pk
        w = lambda c: repr((c.co_code, c.co_consts)) if c else ''; hs = hashlib.md5(repr(([[np.round(np.asarray(x, float), 5).tolist() if not isinstance(x, str) else x for x in e] for e in s.L], fein, ziel, np.asarray(rand).tolist() if rand is not None else 0)).encode() + (re.sub(r'0x[0-9a-f]+', '', w(rauh.__code__) + repr([repr(c.cell_contents)[:80] for c in rauh.__closure__ or []])).encode() if rauh else b'')).hexdigest(); pf = os.environ.get('BAU', '/tmp/zb') + '/ton/' + hs
        if os.path.exists(pf): P, F = pk.load(open(pf, 'rb'))
        else:
            P, F = s._roh(fein, ziel, rauh, rand); os.makedirs(os.path.dirname(pf), exist_ok=True); tmp = pf + str(os.getpid()); pk.dump((P.astype(np.float32), F.astype(np.int32)), open(tmp, 'wb')); os.replace(tmp, pf)
        P = P.astype(float); F = F.astype(int); z = int(len(F) * je(1, .8, .25)); z = max(z, je(0, 260, 90))
        if L.stufe != 'voll' and z < len(F): mi = P.mean(0); sk = 1 / np.ptp(P, axis=0).max(); P, F = fs.simplify(((P - mi) * sk).astype(np.float32), F.astype(np.int32), target_count=z, agg=4); P = P.astype(float) / sk + mi; F = np.asarray(F, int)
        _, C = s.wert(P, True); m = M(P, None, None, C, None, F); m.N = normalen(P, F, None); return m
    def _roh(s, fein, ziel, rauh, rand):
        lo = np.min([np.minimum(e[1] - (np.max(e[2]) * 1.8 if e[0] != 'k' else max(e[3])), (e[2] - max(e[3])) if e[0] == 'k' else 1e9) for e in s.L if not e[6]], axis=0) - fein * 3 - s.k; hi = np.max([np.maximum(e[1] + (np.max(e[2]) * 1.8 if e[0] != 'k' else max(e[3])), (e[2] + max(e[3])) if e[0] == 'k' else -1e9) for e in s.L if not e[6]], axis=0) + fein * 3 + s.k
        if rand is not None: lo = np.maximum(lo, rand[0]); hi = np.minimum(hi, rand[1])
        g = [np.arange(a, b + fein, fein) for a, b in zip(lo, hi)]; G = np.stack(np.meshgrid(*g, indexing='ij'), -1); d = np.concatenate([s.wert(G[i:i + 12]) for i in range(0, len(G), 12)])
        if rauh is not None: d = d + rauh(G)
        P, F, _, _ = marching_cubes(d, 0.0); P = P * fein + lo; F = F[:, ::-1]
        if ziel and len(F) > ziel: P, F = fs.simplify(P.astype(np.float32), F.astype(np.int32), target_count=int(ziel), agg=4); P = P.astype(float)
        vol = np.einsum('ij,ij->i', P[F[:, 0]], np.cross(P[F[:, 1]], P[F[:, 2]])).sum()
        return P, F[:, ::-1] if vol < 0 else F


def rausch(P, f=1.0, saat=0, okt=3):
    """Glattes Rauschen −1…1 aus gedrehten Sinusfeldern."""
    r = np.random.default_rng(saat); o = np.zeros(P.shape[:-1]); a = 1.0; s = 0
    for _ in range(okt):
        A = r.normal(size=(5, 3)); A *= f / np.linalg.norm(A, axis=1, keepdims=True) * r.uniform(0.7, 1.4, (5, 1)); ph = r.uniform(0, TAU, 5); o = o + a * np.sin(P @ A.T + ph + 1.3 * np.sin((P @ A.T)[..., ::-1] * 0.7 + ph)).mean(-1); s += a; a *= 0.5; f *= 2.1
    return o / s * 1.6
def knitter(P, f, saat=0): return 1 - 2 * np.abs(rausch(P, f, saat, 3))   # Grate


def faerbe(m, fn): m = m.kopie(); m.C = np.clip(fn(m.P, m.N, m.C), 0, 4); return m
def streu(m, s=0.12, f=30, saat=1): return faerbe(m, lambda P, N, C: C * (1 + s * rausch(P, f, saat, 2)[:, None]))
def mix(a, b, t): t = np.asarray(t)[..., None]; return lin(a) * (1 - t) + lin(b) * t if isinstance(a, str) else a * (1 - t) + (lin(b) if isinstance(b, str) else b) * t
def stufe(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def gitter(fn, nu, nv, farbe, um=False):
    """Fläche aus fn(u, v) -> (.., 3), farbe(P, N) -> Farben; eine Seite (um dreht sie)."""
    nu, nv = (nu if nu < 3 else max(3, round(nu * fk()))), (nv if nv < 3 else max(3, round(nv * fk()))); u, v = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing='ij'); P = np.asarray(fn(u, v), float).reshape(-1, 3); F = bau._gitter(nu + 1, nv + 1); F = F[:, ::-1] if um else F
    m = M(P, None, None, None, None, F); m.N = normalen(P, F, None); m.C = farbe(P, m.N) if callable(farbe) else np.tile(lin(farbe), (len(P), 1)); return m
def land(fn, nu, nv, farbe, hin=(0, .5, .85)):
    """Gelände: wie gitter, aber sicher zum Betrachter gedreht."""
    m = gitter(fn, nu, nv, '#ffffff')
    if (m.N @ V(*hin)).mean() < 0: m.F = m.F[:, ::-1]; m.N = -m.N
    m.C = farbe(m.P, m.N) if callable(farbe) else np.tile(lin(farbe), (len(m.P), 1)); return m
def kugel(r, c=(0, 0, 0), farbe='#ffffff', n=16, m=10): n, m = max(n, 5), max(m, 4); return gitter(lambda u, v: np.stack([np.cos(u * TAU) * np.sin(v * np.pi), np.cos(v * np.pi), np.sin(u * TAU) * np.sin(v * np.pi)], -1) * np.asarray(r, float) + V(*c), n, m, farbe)
def karo(r, farbe, h=None):
    """Kleiner Funke: Oktaeder um den Ursprung."""
    h = r * 1.5 if h is None else h; P = V([r, 0, 0], [0, 0, r], [-r, 0, 0], [0, 0, -r], [0, h, 0], [0, -h, 0]); F = np.array([[1, 0, 4], [2, 1, 4], [3, 2, 4], [0, 3, 4], [0, 1, 5], [1, 2, 5], [2, 3, 5], [3, 0, 5]]); m = M(P, P / np.linalg.norm(P, axis=1, keepdims=True), None, np.tile(lin(farbe), (6, 1)), None, F); return m
def stab(a, b, r, farbe, n=8, r2=None): return rohr([a, b], (lambda t: r + ((r2 if r2 is not None else r) - r) * t), n, c=farbe)
def kiste(a, b, farbe, f=0.002): a, b = V(*a), V(*b); return quader(*(b - a), f=f, c=farbe).t(*((a + b) / 2))


def kuppel(farbe, rx=2.6, ry=1.6, rz=1.9, zm=0.05, n=36, m=20, tief=0.4):
    n, m = je((n, m), (n, 40), (26, 46))   # Farbverlauf braucht vor allem Höhenringe
    """Himmel: Innenseite einer halben Kugel hinter dem Bild. farbe(P) -> Farben."""
    return gitter(lambda u, v: np.stack([-np.cos(u * np.pi) * np.cos((v - tief) * np.pi / 2 / (1 - tief * 0) ) * rx, np.sin((v - tief) * np.pi / 2) * ry * 1.25, zm - np.sin(u * np.pi) * np.cos((v - tief) * np.pi / 2) * rz], -1), n, m, lambda P, N: farbe(P))


def nische(s, xw, zt, farbe, leiste, art=HOLZ, oben=.98, unten=-.95, z0=-.03):
    """Seitenwände, Decke und Boden hinter dem Rahmen: Wer schräg ins Bild schaut, sieht einen Raum statt leeren Himmel."""
    for sg in (1, -1):
        a, b = sorted((sg * xw, sg * (xw + .04))); s.dazu(kiste((a, unten, zt), (b, oben, z0), farbe, 0), art=art, w=.5)
        for y in (unten + .06, -.36, oben - .06): s.dazu(kiste((min(sg * (xw - .014), sg * xw), y - .016, zt), (max(sg * (xw - .014), sg * xw), y + .016, z0), leiste, .003), w=.5)
        if art == HOLZ:
            for z in np.linspace(z0 - .06, zt + .10, 4): s.dazu(kiste((min(sg * (xw - .011), sg * xw), unten, z - .018), (max(sg * (xw - .011), sg * xw), oben, z + .018), leiste, .003), w=.5)
    s.dazu(kiste((-xw - .04, oben, zt), (xw + .04, oben + .03, z0), farbe, 0), art=art, w=.4); s.dazu(kiste((-xw - .04, unten - .03, zt), (xw + .04, unten, z0), farbe, 0), art=art, w=.4)


# ---------------------------------------------------------------- Bewegung: gleiche Rechnung wie in zauberbilder.js
def stellung(b, t):
    """Bewegungsliste -> x y z rx ry rz s"""
    o = np.array([0, 0, 0, 0, 0, 0, 1.0])
    for e in b:
        if e[0] == 's': o[e[1]] += e[2] * np.sin(TAU * (e[3] * t + e[4]))
        elif e[0] == 'd': o[3 + e[1]] += e[2] * t
        elif e[0] == 'o': a = TAU * (e[4] * t + e[5]); o[0] += np.cos(a) * e[1]; o[1] += np.sin(a * 2 + 1) * e[2]; o[2] += np.sin(a) * e[3]; o[4] += np.arctan2(-np.sin(a) * e[1] * np.sign(e[4]), np.cos(a) * e[3] * np.sign(e[4])); o[5] += e[6]
        elif e[0] == 'k':
            f = (t / e[1] + e[2]) % 1.0 * e[1]; K = e[4]; i = max(j for j in range(len(K)) if K[j][0] <= f + 1e-9); A = K[i]; B = K[min(i + 1, len(K) - 1)]; w = 0 if B is A else np.clip((f - A[0]) / max(1e-6, B[0] - A[0]), 0, 1); w = w * w * (3 - 2 * w) if e[3] else w; q = np.array(A[1:]) * (1 - w) + np.array(B[1:]) * w; o[:6] += q[:6]; o[6] *= q[6]
    return o


class Szene:
    def __init__(s, name, titel, w, h, tiefe=1.9, **licht):
        s.mild = set(); s.name, s.titel, s.w, s.h, s.tiefe = name, titel, w, h, 1.9; s.St = []; s.T = [dict(n='Welt', e=-1, p=[0, 0, 0], b=[])]
        s.licht = dict(sonne=[0.5, 0.7, 0.6], licht='#fff0d8', schatten='#3a4668', himmel='#6a86b0', nebel='#a8c4dc', dunst=0.25, rand=0.25) | licht
    def teil(s, n, p=(0, 0, 0), b=(), e=0): s.T.append(dict(n=n, e=e if isinstance(e, int) else s.nr(e), p=[round(float(x), 4) for x in p], b=[list(x) for x in b])); return len(s.T) - 1
    def nr(s, n): return next(i for i, t in enumerate(s.T) if t['n'] == n)
    def dazu(s, m, teil=0, art=FEST, p=0.0, q=0.0, g=None, w=1.0, beid=False, nur=None, starr=False):
        """p, q: Zahl oder je Ecke 0…1. g: Glanz. w: Gewicht bei der Dreiecksverteilung. beid: von beiden Seiten sichtbar. nur: nur in diesen Fassungen (voll pc q fern). starr: nicht vereinfachen."""
        if not len(m.F): return
        n = len(m.P); teil = teil if isinstance(teil, int) else s.nr(teil)
        G = m.G if g is None else np.full(n, g)
        s.St.append(dict(P=m.P.copy(), N=m.N.copy(), C=np.clip(m.C, 0, 1).copy(), F=m.F.copy(), G=np.clip(G, 0, 1), t=teil, a=art, p=np.broadcast_to(np.asarray(p, float), n).copy(), q=np.broadcast_to(np.asarray(q, float), n).copy(), w=w, beid=beid, nur=nur, starr=starr or art == HIMMEL and L.stufe != 'voll'))

    # ---- fertig rechnen: verdeckte Dreiecke weg, Umgebungsschatten, Fassungen
    def fertig(s, voll_max=120000):
        from strahlen import ao; from embreex import rtcore_scene as rtcs; from embreex.mesh_construction import TriangleMesh
        off = 0; P, F, N = [], [], []
        for x in s.St: x['ab'] = off; P.append(x['P']); F.append(x['F'] + off); N.append(x['N']); off += len(x['P'])
        P, F, N = np.concatenate(P), np.concatenate(F), np.concatenate(N); fern = np.concatenate([np.full(len(x['F']), x['a'] in (RAUCH, FUNKE, STAUB, HIMMEL) or bool(x['nur'] and 'voll' not in x['nur'])) for x in s.St]); art = np.concatenate([np.full(len(x['P']), x['a']) for x in s.St])
        o = ao(P, N, F[~fern], 0.16, n=10 if SCHNELL else 28); unl = np.isin(art, (GLUT, FENSTER, STERN, LINIE, RAUCH, FUNKE, STAUB, HIMMEL, KRISTALL)); o = np.where(unl, 1.0, 0.34 + 0.66 * o)
        # Sicht: Augen vor dem Bild, Strahl vom Dreieck zum Auge durch die Öffnung; Beidseitiges und Bewegtes bleibt
        sc = rtcs.EmbreeScene(); T0 = np.concatenate([np.full(len(x['F']), x['t'] == 0 and x['a'] not in (RAUCH, FUNKE, STAUB, WIND, FAHNE, HIMMEL) and not (x['nur'] and 'voll' not in x['nur'])) for x in s.St]); fest = F[T0]; TriangleMesh(sc, P[fest].astype(np.float32)) if len(fest) else None
        ce = P[F].mean(1); fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12); sicht = np.zeros(len(F), bool); r = np.random.default_rng(3)
        auge = [(x * d, y * d - 0.1, d) for d in (0.6, 1.6, 4.0) for x, y in ((3.4, 0), (-3.4, 0), (0, 0), (0.9, 0), (-0.9, 0), (1.7, .1), (-1.7, .1), (0, .5), (0, -.6), (.6, -.4), (-.6, -.4), (.5, .4), (-.5, .4), (.3, 0), (-.3, 0))]
        rah = np.concatenate([np.full(len(x['F']), x['a'] in (GOLD, KRISTALL, LACK)) for x in s.St])
        for a in auge:
            D = np.array(a) - ce; l = np.linalg.norm(D, axis=1); D /= l[:, None]; vorn = (fn * D).sum(1) > 0.0; k = -ce[:, 2] / np.where(np.abs(D[:, 2]) > 1e-9, D[:, 2], 1); q = ce + D * k[:, None]; drin = rah | ((np.abs(q[:, 0]) < s.w / 2 + .012) & (np.abs(q[:, 1]) < s.h / 2 + .012))
            c = np.nonzero(vorn & drin & ~sicht)[0]
            if not len(c): continue
            hit = sc.run((ce[c] + fn[c] * 1.5e-3 + D[c] * 1e-3).astype(np.float32), D[c].astype(np.float32), query='DISTANCE') if len(fest) else np.full(len(c), 1e9); sicht[c[hit > l[c] * 0.999]] = True
        f0 = 0; anz = 0
        for x in s.St:
            n = len(x['F']); v = sicht[f0:f0 + n]; f0 += n; a = x['ab']; ne = x['nur'] and 'voll' not in x['nur']; oo = o[a:a + len(x['P'])][:, None]; oo = 1 - (1 - oo) * .5 if x['t'] in s.mild else oo; x['C'] = x['C'] * (oo if not ne else 1)
            if x['beid'] or ne or x['a'] in (RAUCH, FUNKE, STAUB, HIMMEL): v = np.ones(n, bool)
            elif x['t'] or x['a'] in (WIND, FAHNE): v = np.ones(n, bool)
            else:   # ein Ring Nachbarn bleibt stehen, sonst gäbe es Löcher
                e = np.zeros(len(x['P']), bool); e[x['F'][v].ravel()] = True; v = e[x['F']].any(1)
            x['F'] = x['F'][v]; anz += int(v.sum())
        s.St = [x for x in s.St if len(x['F'])]; return s

    def fassung(s, ziel, winzig=0.0, stufe='voll'):
        """Auf ziel Dreiecke verteilen und zusammensetzen: dict P N C G T(teil, art, p, q) F"""
        L = [x for x in s.St if (not x['nur'] or stufe in x['nur']) and (ziel is None or np.ptp(x['P'], axis=0).max() * x['w'] > winzig)]
        zahl = np.array([len(x['F']) for x in L], float)
        if ziel is not None and zahl.sum() > ziel:
            fl = np.array([0.5 * np.linalg.norm(np.cross(x['P'][x['F'][:, 1]] - x['P'][x['F'][:, 0]], x['P'][x['F'][:, 2]] - x['P'][x['F'][:, 0]]), axis=1).sum() for x in L]); wi = np.array([1e6 if x['starr'] or x['nur'] and tuple(x['nur']) != ('voll', 'pc', 'q') else x['w'] for x in L]) * (fl + 2e-4) ** 0.38 * zahl ** 0.45; lo, hi = 0.0, 1e9
            for _ in range(40):
                c = (lo + hi) / 2; lo, hi = (c, hi) if np.minimum(zahl, np.maximum(c * wi, np.minimum(zahl, 6))).sum() < ziel else (lo, c)
            zi = np.minimum(zahl, np.maximum(lo * wi, np.minimum(zahl, 6)))
        else: zi = zahl
        aus = []; off = 0
        for x, z in zip(L, zi):
            y = x if z >= len(x['F']) * 0.93 else kuerzer(x, int(z))
            if not len(y['F']): continue
            u, inv = np.unique(y['F'], return_inverse=True); n = len(u); aus.append([y['P'][u], y['N'][u], y['C'][u], y['G'][u], np.stack([np.full(n, x['t']), np.full(n, x['a']), y['p'][u] * 255, y['q'][u] * 255], 1), inv.reshape(-1, 3) + off, y['F'].shape[0], x['a'], y['P'][y['F']].mean(1)]); off += n
        # hinten zuerst: auf große Entfernung reicht die Tiefe nicht, dann gilt die Reihenfolge
        tz = [np.where(a[8][:, 2] > 0, 5, a[8][:, 2]) - (100 if a[7] == HIMMEL else 0) + (50 if a[7] == STAUB else 0) for a in aus]; F = np.concatenate([a[5] for a in aus]); F = F[np.argsort(np.concatenate(tz), kind='stable')]
        return dict(P=np.concatenate([a[0] for a in aus]), N=np.concatenate([a[1] for a in aus]), C=np.concatenate([a[2] for a in aus]), G=np.concatenate([a[3] for a in aus]), T=np.concatenate([a[4] for a in aus]), F=F)


def kuerzer(x, ziel):
    """Stück vereinfachen: Ecken verschweißen, Kanten zusammenziehen, Farbe, Normale und Werte vom nächsten alten Punkt."""
    P, F = x['P'], x['F']; key = np.round(P * 20000).astype(np.int64); _, erst, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); W = P[erst]; G = inv.ravel()[F]; G = G[(G[:, 0] != G[:, 1]) & (G[:, 1] != G[:, 2]) & (G[:, 0] != G[:, 2])]
    if len(G) <= ziel: return x
    mi = W.mean(0); sk = 1 / max(1e-6, np.ptp(W, axis=0).max()); Q, H = fs.simplify(((W - mi) * sk).astype(np.float32), G.astype(np.int32), target_count=max(4, ziel), agg=5); Q = Q.astype(float) / sk + mi; H = np.asarray(H, int)
    if len(H) < 2: return dict(x, F=np.zeros((0, 3), int))
    fn = np.cross(Q[H[:, 1]] - Q[H[:, 0]], Q[H[:, 2]] - Q[H[:, 0]]); fl = np.linalg.norm(fn, axis=1); ok = fl > 1e-13; H, fn = H[ok], fn[ok] / fl[ok][:, None]
    if len(H) < 2: return dict(x, F=np.zeros((0, 3), int))
    ce = Q[H].mean(1); E = (Q[H] * 0.93 + ce[:, None] * 0.07).reshape(-1, 3); FN = np.repeat(fn, 3, 0); d = np.ptp(W, axis=0).max(); u = np.unique(F); t = cKDTree(np.hstack([P[u], x['N'][u] * d * 0.05])); _, i = t.query(np.hstack([E, FN * d * 0.05])); i = u[i]
    # Normale: glatt aus den neuen Flächen, nur bis 45° Knick
    A = np.zeros_like(Q); 
    for k in range(3): np.add.at(A, H[:, k], fn * fl[ok][:, None])
    A /= np.maximum(np.linalg.norm(A, axis=1, keepdims=True), 1e-12); NN = A[H].reshape(-1, 3); alt = x['N'][i]; al_ = np.where((alt * FN).sum(1)[:, None] > 0.55, alt, np.where((NN * FN).sum(1)[:, None] > 0.7, NN, FN))
    # Rundes (Laub, Wolken, Fell, Haut): eine gemittelte Normale je Ecke aus der feinen Vorlage, sonst sieht man jede Fläche einzeln
    if len(np.unique(np.hstack([key[u], np.round(x['N'][u] * 6)]), axis=0)) < 1.12 * len(np.unique(key[u], axis=0)):
        kl = np.linalg.norm(Q[H[:, 0]] - Q[H[:, 1]], axis=1) + np.linalg.norm(Q[H[:, 1]] - Q[H[:, 2]], axis=1); ra = np.zeros(len(Q)); nz = np.zeros(len(Q))
        for k in range(3): np.add.at(ra, H[:, k], kl / 2); np.add.at(nz, H[:, k], 1)
        ra = ra / np.maximum(nz, 1) * .55 + 1e-9; kk = min(40, len(u)); dd, j = cKDTree(P[u]).query(Q, k=kk); dd = dd.reshape(len(Q), -1); j = u[j.reshape(len(Q), -1)]; w = np.exp(-(dd / ra[:, None]) ** 2) + 1e-6; nj = x['N'][j]; w = w * np.clip((nj * A[:, None]).sum(-1) + .2, 0, 1) + 1e-9; Z = (nj * w[..., None]).sum(1); Z /= np.maximum(np.linalg.norm(Z, axis=1, keepdims=True), 1e-9); Z = Z[H].reshape(-1, 3); al_ = np.where((Z * FN).sum(1)[:, None] > .22, Z, al_)
    NN = al_
    PP = Q[H].reshape(-1, 3); al = np.hstack([PP * 20000, NN * 40, x['C'][i] * 60, x['p'][i, None] * 100, x['q'][i, None] * 100]).round().astype(np.int64); _, e, inv = np.unique(al, axis=0, return_index=True, return_inverse=True); i2 = i[e]
    return dict(x, P=PP[e], N=NN[e], C=x['C'][i2], G=x['G'][i2], p=x['p'][i2], q=x['q'][i2], F=inv.reshape(-1, 3))


# ---------------------------------------------------------------- GLB schreiben
class Glb:
    def __init__(s): s.b = bytearray(); s.j = dict(asset=dict(version='2.0', generator='Zauberbilder'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[])
    def acc(s, A, typ, ziel=None, norm=False, mm=False, nutz=None):
        """nutz: nur so viele Zahlen je Ecke gelten, der Rest füllt auf vier Byte auf (byteStride)."""
        A = np.ascontiguousarray(A); ct = {'f4': 5126, 'u1': 5121, 'i1': 5120, 'u2': 5123, 'i2': 5122, 'u4': 5125}[A.dtype.str[1:]]
        while len(s.b) % 4: s.b.append(0)
        v = dict(buffer=0, byteOffset=len(s.b), byteLength=A.nbytes)
        if ziel: v['target'] = ziel
        if nutz: v['byteStride'] = A.strides[0]
        s.b += A.tobytes(); s.j['bufferViews'].append(v); a = dict(bufferView=len(s.j['bufferViews']) - 1, componentType=ct, count=len(A), type=typ)
        if norm: a['normalized'] = True
        if mm: a['min'] = np.atleast_1d(A.min(0)).tolist()[:nutz]; a['max'] = np.atleast_1d(A.max(0)).tolist()[:nutz]
        s.j['accessors'].append(a); return len(s.j['accessors']) - 1
    def schreib(s, pfad):
        while len(s.b) % 4: s.b.append(0)
        s.j['buffers'] = [dict(byteLength=len(s.b))]; j = json.dumps(s.j, ensure_ascii=False, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
        with open(pfad, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(s.b)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(s.b), 0x004E4942) + s.b)


def spielnetz(g, sz, f, fern):
    """Ein Netz: nahe und ferne Dreiecke hintereinander, Lage als 16 Bit (Maßstab 4 m)."""
    n = len(f['P']); X = {k: np.concatenate([f[k], fern[k]]) for k in 'PNCGT'}; F = np.concatenate([f['F'], fern['F'] + n]); P = np.zeros((len(X['P']), 4), np.int16); P[:, :3] = np.round(np.clip(X['P'] / 4, -1, 1) * 32767); N = np.zeros((len(P), 4), np.int8); N[:, :3] = np.round(X['N'] * 127)
    C = np.round(np.sqrt(np.clip(np.c_[X['C'], X['G'] ** 2], 0, 1)) * 255).astype(np.uint8); T = np.clip(np.round(X['T']), 0, 255).astype(np.uint8); I = F.ravel().astype(np.uint16 if len(P) < 65535 else np.uint32)
    g.j['extensionsUsed'] = g.j['extensionsRequired'] = ['KHR_mesh_quantization']; a = dict(POSITION=g.acc(P, 'VEC3', 34962, True, True, 3), NORMAL=g.acc(N, 'VEC3', 34962, True, False, 3), _ZBF=g.acc(C, 'VEC4', 34962, True), _ZBT=g.acc(T, 'VEC4', 34962))
    li = {k: ([round(float(c), 4) for c in lin(v)] if isinstance(v, str) else v) for k, v in sz.licht.items()}
    g.j['meshes'].append(dict(name=sz.name, primitives=[dict(attributes=a, indices=g.acc(I, 'SCALAR', 34963), material=0)])); g.j['nodes'].append(dict(name='ZB_' + sz.name, mesh=len(g.j['meshes']) - 1, extras=dict(w=sz.w, h=sz.h, tiefe=sz.tiefe, nah=len(f['F']) * 3, licht=li, teile=sz.T))); g.j['scenes'][0]['nodes'].append(len(g.j['nodes']) - 1)


def kasten(sz, f, d=2.2, A=.62):
    """Welt als flacher Schaukasten mit erzwungener Perspektive: Aus d Metern Abstand sieht er aus wie im Spiel, passt aber in A Meter Tiefe und endet am Rahmen.
    Im Spiel schneidet der Shader am Rahmen ab, eine Einzeldatei kann das nicht. Gibt (Netz, Teile mit Maßstab m) zurück."""
    P = f['P'].astype(float).copy(); F = f['F']; art = f['T'][:, 1].astype(int); tl = f['T'][:, 0].astype(int); welt = ~np.isin(art, (GOLD, LACK, KRISTALL, STAUB)); e = V(0, 0, d); st = lambda z: (d + A * np.maximum(-z, 0) / (np.maximum(-z, 0) + A)) / (d + np.maximum(-z, 0))
    wurzel = list(range(len(sz.T)))
    for i, t in enumerate(sz.T): wurzel[i] = 0 if t['e'] < 0 else (i if t['e'] == 0 else wurzel[t['e']])
    ru = np.array(wurzel)[tl]; ms = {}
    for k in set(wurzel) - {0}: w = (ru == k) & welt; ms[k] = float(st(np.array([P[w, 2].mean()]))[0]) if w.any() else 1.0
    q = np.where(ru == 0, st(P[:, 2]), np.array([ms.get(k, 1.0) for k in range(len(sz.T))])[ru]); q = np.where(welt, q, 1.0); P = e + (P - e) * q[:, None]
    X = {k: np.asarray(f[k], float) for k in 'NCGT'}; X['P'] = P; bx, by = sz.w / 2 + .012, sz.h / 2 + .012; schnitt = welt[F[:, 0]]; R = F[~schnitt]; W = F[schnitt]
    for ax, sg, b in ((0, 1, bx), (0, -1, bx), (1, 1, by), (1, -1, by)):   # an den vier Sehstrahl-Ebenen des Rahmens beschneiden
        a = sg * X['P'][:, ax] + np.minimum(X['P'][:, 2], 0) * b / d - b; D = a[W]; inn = D <= 0; n = inn.sum(1); neu = [W[n == 3]]
        for z in (1, 2):
            T = W[n == z]; I = inn[n == z]
            if not len(T): continue
            j = (I if z == 1 else ~I).argmax(1); T = np.take_along_axis(T, (j[:, None] + np.arange(3)) % 3, 1); a0, a1, a2 = (a[T[:, k]] for k in range(3)); u = (a0 / (a0 - a1))[:, None]; v = (a0 / (a0 - a2))[:, None]; m = len(X['P'])
            for k in X: o, p_, r_ = X[k][T[:, 0]], X[k][T[:, 1]], X[k][T[:, 2]]; o, p_, r_ = (y.reshape(len(T), -1) for y in (o, p_, r_)); X[k] = np.concatenate([X[k], (o if k == 'T' else o + (p_ - o) * u).reshape((-1,) + X[k].shape[1:]), (o if k == 'T' else o + (r_ - o) * v).reshape((-1,) + X[k].shape[1:])])
            a = sg * X['P'][:, ax] + np.minimum(X['P'][:, 2], 0) * b / d - b; h = np.arange(len(T)); x1, x2 = m + h, m + len(T) + h
            neu += [np.stack([T[:, 0], x1, x2], 1)] if z == 1 else [np.stack([x1, T[:, 1], T[:, 2]], 1), np.stack([x1, T[:, 2], x2], 1)]
        W = np.concatenate(neu)
    F = np.concatenate([R, W]); u, inv = np.unique(F, return_inverse=True); X = {k: v[u] for k, v in X.items()}; X['F'] = inv.reshape(-1, 3); teile = []
    for i, t in enumerate(sz.T): m = ms.get(wurzel[i], 1.0); teile.append(dict(t, p=(e + (V(*t['p']) - e) * m).tolist() if m != 1.0 else t['p'], m=m))
    return X, teile


def einzeln(sz, pfad, f, dauer=8.0, takt=8, vs='ZB', kiste=True, matt=None):
    """Einzeldatei zum Ansehen: übliche Ecken-Farben, je bewegtem Teil ein Knoten, Clip „Idle“. Gibt das geschriebene Netz zurück."""
    f, teile = kasten(sz, f) if kiste else (f, [dict(t, m=1.0) for t in sz.T])
    g = Glb(); J = g.j; J['materials'] = [dict(name=vs + '_Farbe', pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=0.75)), dict(name=vs + '_Leuchten', pbrMetallicRoughness=dict(baseColorFactor=[0, 0, 0, 1], metallicFactor=0), emissiveFactor=[1, 1, 1]), dict(name=vs + '_Gold', pbrMetallicRoughness=dict(metallicFactor=0.85, roughnessFactor=0.35))]
    J['materials'][1] = dict(name=vs + '_Himmel', pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=1), extensions={'KHR_materials_unlit': {}}); J['extensionsUsed'] = ['KHR_materials_unlit']
    art = f['T'][:, 1].astype(int); tl = f['T'][:, 0].astype(int); mat = np.where(np.isin(art, (GLUT, RAUCH, FUNKE, FENSTER, LINIE, STERN, KRISTALL, STAUB, HIMMEL)), 1, np.where(art == GOLD, 2, 0)) if matt is None else matt(art); idx = []
    for i, t in enumerate(teile):
        pr = []; off = V(*t['p'])
        for m in range(3):
            w = (tl[f['F'][:, 0]] == i) & (mat[f['F'][:, 0]] == m)
            if not w.any(): continue
            u, inv = np.unique(f['F'][w], return_inverse=True); C = np.ones((len(u), 4)); C[:, :3] = f['C'][u]; NN = f['N'][u]; NN = NN / np.maximum(np.linalg.norm(NN, axis=1, keepdims=True), 1e-9); NN[np.linalg.norm(NN, axis=1) < .5] = [0, 1, 0]
            pr.append(dict(attributes=dict(POSITION=g.acc((f['P'][u] - off).astype(np.float32), 'VEC3', 34962, mm=True), NORMAL=g.acc(NN.astype(np.float32), 'VEC3', 34962), COLOR_0=g.acc((np.clip(C, 0, 1) * 65535).astype(np.uint16), 'VEC4', 34962, True)), indices=g.acc(inv.ravel().astype(np.uint32), 'SCALAR', 34963), material=m))
        pp = V(*teile[t['e']]['p']) if t['e'] >= 0 else V(0, 0, 0); no = dict(name=f'{vs}_{sz.name}_{t["n"]}', translation=(off - pp).tolist())
        if pr: J['meshes'].append(dict(name=no['name'], primitives=pr)); no['mesh'] = len(J['meshes']) - 1
        J['nodes'].append(no); idx.append(len(J['nodes']) - 1)
        if t['e'] >= 0: J['nodes'][t['e']].setdefault('children', []).append(i)
    J['scenes'][0]['nodes'] = [0]; ti = np.arange(0, dauer + 1e-6, 1 / takt).astype(np.float32); an = dict(name='Idle', samplers=[], channels=[]); ia = None
    for i, t in enumerate(teile):
        if not t['b']: continue
        ia = g.acc(ti, 'SCALAR', mm=True) if ia is None else ia; O = np.array([stellung(t['b'], x) for x in ti]); O[:, :3] *= t['m']; pp = V(*t['p']) - V(*teile[t['e']]['p'])
        def q(o):
            c, s_ = np.cos(o[3:6] / 2), np.sin(o[3:6] / 2); return [s_[0] * c[1] * c[2] - c[0] * s_[1] * s_[2], c[0] * s_[1] * c[2] + s_[0] * c[1] * s_[2], c[0] * c[1] * s_[2] - s_[0] * s_[1] * c[2], c[0] * c[1] * c[2] + s_[0] * s_[1] * s_[2]]
        Q = np.array([q(o) for o in O]); Q /= np.linalg.norm(Q, axis=1, keepdims=True)
        for A, typ, ziel in ((O[:, :3] + pp, 'VEC3', 'translation'), (Q, 'VEC4', 'rotation'), (np.repeat(O[:, 6:7], 3, 1), 'VEC3', 'scale')):
            if ziel != 'translation' and np.abs(A[0] - ([0, 0, 0, 1] if ziel == 'rotation' else 1)).max() > 1e-6 or ziel == 'translation': J['nodes'][i][ziel] = A[0].tolist()   # Ruhestellung = Anfang der Bewegung
            if np.ptp(A, axis=0).max() < 1e-6: continue
            an['samplers'].append(dict(input=ia, output=g.acc(A.astype(np.float32), typ), interpolation='LINEAR')); an['channels'].append(dict(sampler=len(an['samplers']) - 1, target=dict(node=i, path=ziel)))
    if an['channels']: J['animations'] = [an]
    g.schreib(pfad); return f


def rand_(P, W, farbe, tief=.25):
    """Vordere Kante eines Geländes senkrecht nach unten ziehen, damit unter dem Boden kein Himmel steht. P: Punkte der Kante."""
    n = len(P); Q = np.vstack([P + V(0, -.004, -.07), P, P * [1, .3, 1] + V(0, -.42, 0), P * [1, 0, 1] + V(0, -.62, 0)]); i = np.arange(n - 1); F = np.concatenate([np.stack([i + k, i + k + n, i + k + 1], 1) for k in (0, n, 2 * n)] + [np.stack([i + k + 1, i + k + n, i + k + n + 1], 1) for k in (0, n, 2 * n)])   # oberste Reihe: Lippe unter dem Boden, schließt Spalte in groben Fassungen
    m = M(Q, np.vstack([np.tile(V(0, 1.0, .1), (n, 1)), np.tile(V(0, .5, .86), (n, 1)), np.tile(V(0, .35, .94), (2 * n, 1))]), None, np.vstack([np.tile(lin(farbe), (2 * n, 1)), np.tile(lin(farbe) * .45, (n, 1)), np.tile(lin(farbe) * .2, (n, 1))]), None, F)
    if np.cross(Q[n + 1] - Q[n], Q[2 * n] - Q[n])[2] > 0: m.F = m.F[:, ::-1]
    return m
def flach(poly, farbe, z=0.0):
    """Ebenes Vieleck, Vorderseite +z."""
    Q = np.asarray(poly, float); t = bau.earcutq(Q); return M(np.c_[Q, np.full(len(Q), z)], np.tile([0, 0, 1.0], (len(Q), 1)), None, np.tile(lin(farbe), (len(Q), 1)), None, t)
def zwei(m, dunkel=.8, d=.0014): return m + M(m.P - m.N * d, -m.N, None, m.C * dunkel, None, m.F[:, ::-1])   # Vorder- und Rückseite
def bogenform(b, h, spitz=1.2, n=11): a = np.linspace(0, np.pi, n); return np.vstack([[[-b, 0], [b, 0]], np.stack([np.cos(a) * b, h + np.sin(a) * b * spitz], 1)])
def ringrohr(r, d, farbe, n=32, m=8, g=.6, rx=None): a = np.linspace(0, TAU, max(8, round(n * fk())) + 1); return rohr(np.stack([np.cos(a) * r, np.sin(a) * (rx or r), 0 * a], 1), d, m, geschlossen=True, c=farbe, g=g)

"""Kreaturen in High Poly auf dem vorhandenen Skelett.
Körper = weich verschmolzene Formen, jede gehört zu einem Knochen: daraus entstehen Oberfläche, Hautgewichte und Farben zugleich.
Harte Teile (Klauen, Blätter, Rüstung) kommen aus dem Formenbaukasten. Alles teilt sich eine abgewickelte Textur (Farbe, Relief, Glut).
Fassungen: voll = unterteilte Fläche mit echten Details, pc = ca. 6–14 Tsd. Dreiecke mit Relieftextur, q = Quest, ca. 2–3,5 Tsd. mit kleiner Farbtextur."""
import json, os, io, subprocess, struct, tempfile, time
import numpy as np
import sdfn as S3
import sdf as SDF
import bau, asset, ding
from bau import M, S, lin, spline, kugel, TAU
from ding import *
from natur import norm, rampe
V3 = lambda *v: np.array(v, float)
HIER = os.path.dirname(os.path.abspath(__file__))
MESHOPT = os.environ.get('MESHOPT', '/tmp/claude-0/s/770833075347/scratchpad/mopt/node_modules/meshoptimizer')


def rotm(rx=0, ry=0, rz=0): return SDF.rot(rx, ry, rz)


# ------------------------------------------------------------------ Gruppen
class Gruppe:
    def __init__(g, name, art='haut', mass=1.0, anteil=1.0, vox=None, k=0.05, amp=1.0, saum=0.35):
        g.name, g.art, g.mass, g.anteil, g.vox, g.k0 = name, art, mass, anteil, vox, k; g.Q, g.knochen, g.farbe, g.zieh = [], [], [], []; g.malen = []; g.grob = None; g.fein = None; g.glut = None; g.frei = None; g.amp = amp; g.saum = saum
        g.fest = None; g.wfn = None; g.schnapp = None; g.fein_teil = False   # feste Dreieckszahl, eigene Gewichte wfn(P, W, Knochen), gehört zum Gesicht (wird getrennt vereinfacht)

    def _add(g, kn, q, c, k, op, zieh): q[29] = max(k if k is not None else g.k0, 1e-6); q[30] = op; g.Q.append(q); g.knochen.append(kn); g.farbe.append(lin(c) if isinstance(c, str) else V3(*c) if c is not None else V3(1, 1, 1)); g.zieh.append(zieh); return g

    def kette(g, kn, L, c='#ffffff', k=None, sx=1.0, sy=1.0, seite=(1, 0, 0), op=0, zieh=1.0):
        """L = [(x, y, z, r), …]; kn = Knochen oder Liste (je Abschnitt)."""
        n = len(L) - 1; kn = [kn] * n if isinstance(kn, str) else kn; c = [c] * n if isinstance(c, str) or c is None or isinstance(c, np.ndarray) and c.ndim == 1 else c
        for i, (a, b) in enumerate(zip(L[:-1], L[1:])):
            q = np.zeros(S3.SP); a_, b_ = V3(*a[:3]), V3(*b[:3]); d = b_ - a_; l = max(np.linalg.norm(d), 1e-6); d = d / l; s = V3(*seite); s = s - d * (s @ d); s = s / max(np.linalg.norm(s), 1e-9) if np.linalg.norm(s) > 1e-3 else norm(np.cross(d, [0.3, 0.5, 0.8])); q[1:4], q[4:7], q[7], q[8], q[9], q[10] = a_, b_, a[3], b[3], sx, sy; q[11:14], q[14:17], q[31] = s, np.cross(d, s), l * l; g._add(kn[min(i, len(kn) - 1)], q, c[min(i, len(c) - 1)], k, op, zieh)
        return g

    def ei(g, kn, p, r, c='#ffffff', dreh=None, k=None, op=0, achse=(0, 0, 1), zieh=1.0):
        q = np.zeros(S3.SP); q[0] = 1; q[1:4] = p; q[17:26] = (rotm(*dreh) if dreh is not None else np.eye(3)).ravel(); q[26:29] = r if np.ndim(r) else (r, r, r); q[11:14] = achse if dreh is None else rotm(*dreh) @ V3(*achse); return g._add(kn, q, c, k, op, zieh)

    def quader(g, kn, p, h, f=0.01, c='#ffffff', dreh=None, k=None, op=0, achse=(0, 0, 1), zieh=1.0):
        q = np.zeros(S3.SP); q[0] = 2; q[1:4] = p; q[17:26] = (rotm(*dreh) if dreh is not None else np.eye(3)).ravel(); q[26:29] = h; q[32] = f; q[11:14] = achse; return g._add(kn, q, c, k, op, zieh)

    def fertig(g): g.Qa = np.array(g.Q); g.add = np.where(g.Qa[:, 30] < 0.5)[0]; return g
    def f(g, P): d = S3.werte(np.asarray(P, float), g.Qa); return d - g.grob(np.asarray(P, float), g) if g.grob else d
    def grad(g, P, e):
        K = np.array([[1, -1, -1], [-1, -1, 1], [-1, 1, -1], [1, 1, 1]], float); return norm(sum(k * g.f(P + e * k)[:, None] for k in K))
    def drauf(g, P, e, n=3):
        for _ in range(n): d = g.f(P); N = g.grad(P, e); P = P - N * np.clip(d, -6 * e * 8, 6 * e * 8)[:, None]
        return P, g.grad(P, e)
    def einfluss(g, P, D=None): return S3.einzeln(np.asarray(P, float), g.Qa) if D is None else D
    def gewichte(g, P, weich, D=None):
        D = g.einfluss(P, D)[:, g.add]; z = np.array(g.zieh)[g.add]; m = D.min(1, keepdims=True); return np.exp(-(D - m) / (weich * z[None])), [g.knochen[i] for i in g.add]
    def grundfarbe(g, P, saum, seed=3):
        D = g.einfluss(P)[:, g.add]; m = D.min(1, keepdims=True); r = S3.nz(P, 0.35 / saum, seed, 3); w = np.exp(-np.clip((D - m) / saum * 1.4 + 0.9 * r[:, None] * np.sin(np.arange(D.shape[1]) * 2.4)[None] * 0.35, 0, 40)); w /= w.sum(1, keepdims=True); return w @ np.array(g.farbe)[g.add], D


# ------------------------------------------------------------------ feine Oberfläche: liefert Höhe (0…1) und Tönung
def oberflaeche(g, P, gr):
    """gr = Körpergröße (Maßstab der Muster). Rückgabe: Höhe in Metern, Farbfaktor."""
    if g.fein: return g.fein(P, g)
    a, f = g.art, 1.0 / (gr * g.mass); D = g.einfluss(P).astype(np.float64); idx = g.add
    if a == 'fell':
        h = S3.straehnen(P, D, g.Qa, idx, 13 * f, 0.13, 11, 2, 0); s = S3.straehnen(P, D, g.Qa, idx, 48 * f, 0.10, 23, 3, 0); v = 0.55 * h + 0.45 * s; return gr * g.mass * 0.0075 * g.amp * v, (1 + 0.20 * v + 0.10 * S3.nz(P, 3 * f, 5, 2))[:, None]
    if a == 'federn':
        h = S3.straehnen(P, D, g.Qa, idx, 9 * f, 0.30, 11, 2, 0.8); s = S3.straehnen(P, D, g.Qa, idx, 60 * f, 0.08, 23, 2, 0); return gr * g.mass * 0.008 * g.amp * (0.7 * h + 0.3 * s), (1 + 0.16 * h + 0.08 * s)[:, None]
    if a == 'rinde':
        h = S3.straehnen(P, D, g.Qa, idx, 7 * f, 0.16, 31, 3, 0.7); s = S3.straehnen(P, D, g.Qa, idx, 32 * f, 0.12, 37, 2, 0); v = 0.7 * h + 0.3 * s; return gr * g.mass * 0.013 * g.amp * v, (1 + 0.36 * v)[:, None]
    if a == 'schuppen':
        z = S3.zellen(P, 15 * f, 3); k = np.clip((z[:, 1] - z[:, 0]) * 2.2, 0, 1) ** 0.6; n = S3.nz(P, 4 * f, 3, 2); return gr * g.mass * 0.0070 * g.amp * k, (0.72 + 0.36 * k + 0.10 * z[:, 2] + 0.08 * n)[:, None]
    if a == 'chitin':
        n = S3.nz(P, 5 * f, 3, 3); z = S3.zellen(P, 34 * f, 5); g_ = np.clip(1 - z[:, 0] * 2.6, 0, 1); return gr * g.mass * 0.0040 * g.amp * (0.6 * n - 0.6 * g_), (1 + 0.13 * n - 0.20 * g_)[:, None]
    if a == 'stoff':
        n = S3.nz(P, 4 * f, 3, 3); w = np.sin(P[:, 1] * 330 * f) * np.sin((P[:, 0] + P[:, 2]) * 330 * f); return gr * g.mass * 0.0040 * g.amp * (n + 0.18 * w), (1 + 0.11 * n + 0.05 * w)[:, None]
    if a == 'leder':
        z = S3.zellen(P, 26 * f, 9); k = np.clip((z[:, 1] - z[:, 0]) * 2.4, 0, 1) ** 0.5; n = S3.nz(P, 5 * f, 3, 3); return gr * g.mass * 0.0036 * g.amp * (k + 0.7 * n), (0.84 + 0.20 * k + 0.13 * n)[:, None]
    if a == 'stein':
        n = S3.nz(P, 5 * f, 3, 4); z = S3.zellen(P, 5 * f, 9); r = np.clip(1 - (z[:, 1] - z[:, 0]) * 9, 0, 1); return gr * g.mass * 0.010 * g.amp * (n - 0.7 * r), (1 + 0.20 * n - 0.40 * r)[:, None]
    if a == 'moos':
        n = S3.nz(P, 16 * f, 3, 4); m = S3.nz(P, 5 * f, 7, 2); return gr * g.mass * 0.012 * g.amp * n, (1 + 0.34 * n + 0.16 * m)[:, None]
    if a == 'metall':
        n = S3.nz(P, 9 * f, 3, 3); return gr * g.mass * 0.0016 * g.amp * n, (1 + 0.12 * n)[:, None]
    if a == 'glatt': return np.zeros(len(P)), np.ones((len(P), 1))
    n = S3.nz(P, 9 * f, 3, 3); z = S3.zellen(P, 46 * f, 5); w = np.clip(z[:, 1] - z[:, 0], 0, 1); return gr * g.mass * 0.0028 * g.amp * (n + 0.6 * w), (0.96 + 0.10 * n + 0.07 * w)[:, None]   # Haut


# ------------------------------------------------------------------ Kreatur
class Wesen:
    def __init__(s, name, de, alt, gr, tri=(9000, 2800), tex=1024, unter=3, weich=0.03, mat='Runes', mal=1.0):
        """gr = Körpergröße in Metern des Modells; tri = Dreiecke der PC- und Quest-Fassung."""
        s.name, s.de, s.gr, s.tri, s.tex, s.unter, s.weich, s.mat = name, de, gr, tri, tex, unter, weich * gr, mat; j = json.load(open(alt)); s.alt = j; s.mal = mal; s.K, s.E, s.P = [], {}, {}
        for k in j['knochen']: s.K.append(k['name']); s.E[k['name']] = k['eltern']; s.P[k['name']] = V3(*k['t']) * mal + (s.P[k['eltern']] if k['eltern'] else 0)
        s.gruppen, s.teile, s.feder = {}, [], []; s.clips = {}; s.haut = None
        for n, kan in j['clips'].items(): s.clips[n] = s._clip(kan)
        S.art = 'pc'; S.q = 0.62; S.spar = False; S.rng = np.random.default_rng(5)

    # ---- Aufbau
    def g(s, name, art='haut', **k):
        if name not in s.gruppen: s.gruppen[name] = Gruppe(name, art, **{'k': 0.03 * s.gr, **k}); s.haut = s.haut or name
        return s.gruppen[name]
    def knochen(s, name, eltern, p, feder=None):
        """Zusätzlicher Knochen; feder = (Steifheit, Dämpfung, Schwerkraft) → schwingt in allen Clips von selbst nach."""
        s.K.append(name); s.E[name] = eltern; s.P[name] = V3(*p)
        if feder: s.feder.append((name, feder))
        return name
    def teil(s, m, kn=None, mal=None, glut=None, unter=None, art=None, anker=None, weich=False, matt=1.0, rund=True):
        """Teil aus dem Formenbaukasten. kn = Knochen (starr) oder None (folgt der Haut am Anker). mal(P, N, C) -> C. glut = Farbe oder Funktion."""
        if m.tris: s.teile.append(dict(m=m, kn=kn, mal=mal, glut=glut, unter=unter, anker=anker, weich=weich, matt=matt, rund=rund))
    def auge(s, kn, p, r, blick=(0, 0, 1), iris='#ffb020', pupille='#140a08', weiss='#fff6e4', gross=0.72, pup=0.36, schlitz=1.0, glut=None, form=(1.0, 1.0), neig=0.0, platt=1.0, licht=True, spalt=None):
        """Augapfel mit gemalter Iris, Pupille und Glanzpunkt."""
        b, o, u = achsen(blick, neig if p[0] >= 0 else -neig); A = form[0] * np.outer(o, o) + form[1] * np.outer(u, u) + platt * np.outer(b, b); Ai = np.linalg.inv(A); m = kugel(r, 20 / S.q, 'weiss', '#ffffff').mat(A).t(*p); c0 = V3(*p); l_ = norm(b + 0.42 * u + 0.30 * o)
        def mal(P, N, C):
            d = norm((P - c0) @ Ai.T); x, y, z = d @ o, d @ u, d @ b; w = np.arccos(np.clip(z, -1, 1)); a = np.arctan2(y, x); st = 0.5 + 0.5 * S3.nz(np.c_[np.cos(a) * 9, np.sin(a) * 9, w * 2], 1.3, 5, 2); wp = np.sqrt((x / schlitz) ** 2 + y ** 2); wp = np.where(z > 0, np.arcsin(np.clip(wp, 0, 1)), 9)
            I = lin(iris) * (0.55 + 0.75 * st[:, None]) * (0.62 + 0.75 * np.clip(w / gross, 0, 1) ** 1.5)[:, None]; k = lambda x_, b_: np.clip((b_ - x_) / 0.05 + 0.5, 0, 1)[:, None]; C = lin(weiss) * np.ones((len(P), 1)) * (1 - 0.35 * np.clip((w - 1.0) / 0.6, 0, 1))[:, None]; q = k(w, gross); C = C * (1 - q) + I * q; q = k(w, gross) * (1 - k(w, gross - 0.10)); C = C * (1 - 0.75 * q); q = k(wp, pup); C = C * (1 - q) + lin(pupille) * q
            if spalt: ws = np.where(z > 0, np.arcsin(np.clip(np.sqrt((x / spalt[0]) ** 2 + (y / spalt[1]) ** 2), 0, 1)), 9); q = np.clip((1.0 - ws) / .30 + .5, 0, 1)[:, None]; C = C * (1 - q) + lin(spalt[2]) * q   # Schlitzpupille im Leuchtauge: gibt dem Blick eine Richtung
            if licht: q = k(np.arccos(np.clip(d @ l_, -1, 1)), 0.20); C = C * (1 - q) + q; q = k(np.arccos(np.clip(d @ norm(b - 0.35 * u - 0.3 * o), -1, 1)), 0.09); C = C * (1 - 0.8 * q) + 0.8 * q
            return C
        def gl(P, N, C): return C * 0 + lin(glut) * np.clip(mal(P, N, C).mean(1, keepdims=True) * 1.6, 0, 1)
        n_ = len(s.teile); s.teil(m, kn, mal, gl if glut else None)
        if len(s.teile) > n_: s.teile[-1]['auge'] = (c0, r, b); s.teile[-1]['augform'] = (form, platt, o, u)
    def lid(s, g, kn, p, r, blick, c, auf=0.42, neig=0.0, form=(1.0, 1.0), k=0.012, unten=None, dick=1.10):
        """Oberlid (und Unterlid) als Teil des Körpers; auf = wie weit es über der Augenmitte sitzt, neig = Neigung nach außen oben."""
        b, o, u = achsen(blick, neig if p[0] >= 0 else -neig); R = np.stack([o, u, b], 1)
        for q, h in ((auf, 1), (unten, -1)):
            if q is not None: g.ei(kn, V3(*p) + u * r * q * form[1] * h - b * r * .10, (r * dick * form[0], r * .82 * form[1], r * dick), c, None, k * s.gr); g.Q[-1][17:26] = R.ravel()
    def fokus(s, p, radius, f=1.6): s.fok = (V3(*p), radius, f); return s
    koerper_min = 1500   # so viele Dreiecke bekommen die weichen Körper mindestens
    fok = None; aofix = None   # aofix(P, PG, A): Umgebungsschatten dort richten, wo Flächen absichtlich dicht übereinander liegen
    def _warp(s, P, zurueck=False):
        """Gesicht beim Vereinfachen und Abwickeln vergrößern: dort liegen dann mehr Dreiecke und Bildpunkte."""
        if s.fok is None: return P
        c, R, f = s.fok; t = np.linspace(0, 12 * R, 4000); w = t * (1 + (f - 1) * np.exp(-(t / R) ** 2)); d = P - c; l = np.linalg.norm(d, axis=1); n = np.interp(l, w, t) if zurueck else np.interp(l, t, w); n = np.where(l > (w[-1] if zurueck else t[-1]), l, n); return c + d * (n / np.maximum(l, 1e-9))[:, None]

    # ---- Bewegung
    def _clip(s, kan):
        T = max(c['t'][-1] for c in kan); n = max(8, int(round(T * 30))) + 1; t = np.linspace(0, T, n); c = dict(t=t, rot={}, pos={}, scl={})
        for k in kan:
            v = np.array(k['v']).reshape(len(k['t']), -1); a = np.array(k['t'])
            if k['p'] == 'rotation':
                for i in range(1, len(v)):
                    if v[i] @ v[i - 1] < 0: v[i] = -v[i]
            q = np.stack([np.interp(t, a, v[:, i]) for i in range(v.shape[1])], 1)
            if k['p'] == 'rotation': c['rot'][k['k']] = q / np.linalg.norm(q, axis=1, keepdims=True)
            elif k['p'] == 'translation': c['pos'][k['k']] = q * s.mal
            else: c['scl'][k['k']] = q
        return c
    def ruhe(s, b): return s.P[b] - (s.P[s.E[b]] if s.E[b] else 0)
    def dazu(s, clip, b, fn):
        """Zusätzliche Drehung (Grad um x, y, z) je Zeitpunkt; fn(p) mit p = 0…1 über den Clip."""
        c = s.clips[clip]; p = c['t'] / c['t'][-1]; e = np.array(np.broadcast_arrays(*[np.asarray(x, float) for x in fn(p)])).T if not np.ndim(fn) else fn; q = quats(np.broadcast_to(e, (len(p), 3))); c['rot'][b] = qm(c['rot'].get(b, np.tile([0, 0, 0, 1.0], (len(p), 1))), q)
    def schieb(s, clip, b, fn):
        c = s.clips[clip]; p = c['t'] / c['t'][-1]; e = np.array(np.broadcast_arrays(*[np.asarray(x, float) + 0 * p for x in fn(p)])).T; c['pos'][b] = c['pos'].get(b, np.tile(s.ruhe(b), (len(p), 1))) + e
    def dehn(s, clip, b, fn):
        c = s.clips[clip]; p = c['t'] / c['t'][-1]; e = np.array(np.broadcast_arrays(*[np.asarray(x, float) + 0 * p for x in fn(p)])).T; c['scl'][b] = c['scl'].get(b, np.ones((len(p), 3))) * e
    def neu(s, name, dauer, posen, basis=None, schleife=False):
        """Clip aus Posen: [(t in 0…1, {Knochen: (rx, ry, rz), 'Knochen.pos': (x, y, z), 'Knochen.scl': (x, y, z)}), …]; dazwischen weich (Hermite)."""
        n = int(round(dauer * 30)) + 1; t = np.linspace(0, 1, n); c = dict(t=t * dauer, rot={}, pos={}, scl={}); ks = sorted({k for _, p in posen for k in p}); T = np.array([a for a, _ in posen])
        if basis: B = s.clips[basis]; c['rot'] = {k: v[:1].repeat(n, 0) for k, v in B['rot'].items()}; c['pos'] = {k: v[:1].repeat(n, 0) for k, v in B['pos'].items()}
        for k in ks:
            nul = (1, 1, 1) if k.endswith('.scl') else (0, 0, 0); V = []; last = nul
            for _, p in posen: last = p.get(k, last); V.append(last)
            v = weichkurve(T, np.array(V, float), t, schleife)
            if k.endswith('.pos'): b = k[:-4]; c['pos'][b] = c['pos'].get(b, np.tile(s.ruhe(b), (n, 1))) + v
            elif k.endswith('.scl'): c['scl'][k[:-4]] = v
            else: c['rot'][k] = qm(c['rot'].get(k, np.tile([0, 0, 0, 1.0], (n, 1))), quats(v))
        s.clips[name] = c
    def welt(s, c):
        n = len(c['t']); R, T, Z = {}, {}, {}
        for b in s.K:
            q = rm(c['rot'].get(b, np.tile([0, 0, 0, 1.0], (n, 1)))); t = c['pos'].get(b, np.tile(s.ruhe(b), (n, 1))); z = c['scl'].get(b, np.ones((n, 3))); e = s.E[b]
            if e is None: T[b] = t; A = q
            else: T[b] = T[e] + np.einsum('nij,nj->ni', R[e], t); A = R[e] @ q
            R[b] = A * z[:, None, :]
        return R, T
    # Ein federndes Teil schlägt höchstens 65° aus seiner Zielrichtung aus, sonst klappt es bei schnellen Schlägen um
    @staticmethod
    def _kegel(q, z, lim=1.13):
        lq, lz = np.linalg.norm(q), np.linalg.norm(z)
        if lq < 1e-9 or lz < 1e-9: return q
        u, w = q / lq, z / lz; c = float(np.clip(u @ w, -1, 1))
        if c >= np.cos(lim): return q
        r = u - w * c; n = np.linalg.norm(r); r = r / n if n > 1e-6 else norm(np.cross(w, V3(0.3, 1, 0.2)))
        return lq * (w * np.cos(lim) + r * np.sin(lim))

    def federn(s, schleifen=('Idle', 'Move', 'Walk', 'Fly', 'Gallop', 'Eating', 'Jump')):
        for nm, c in s.clips.items():
            loop = nm in schleifen
            for b, (k, d, gr) in s.feder:
                kind = [x for x in s.K if s.E[x] == b]; tip = s.P[kind[0]] if kind and any(f[0] == kind[0] for f in s.feder) else s.P[b] + s.spitze.get(b, V3(0, 0.1 * s.gr, 0)); L = tip - s.P[b]; l = np.linalg.norm(L); e = s.E[b]; R, T = s.welt(c); fest = T[e] + np.einsum('nij,j->ni', R[e], s.P[b] - s.P[e]); bas = c['rot'].get(b); Rb = R[e] @ rm(bas) if bas is not None else R[e]; ziel = fest + np.einsum('nij,j->ni', Rb, L); n = len(c['t']); dt = c['t'][1] / 8; x = ziel[0].copy(); v = np.zeros(3); out = np.zeros((n, 3)); runden = 3 if loop else 1
                for r in range(runden):
                    for i in range(n - 1 if loop else n):
                        out[i] = x; j = min(i + 1, n - 1)
                        for u in range(8):
                            w = (u + 1) / 8; z = ziel[i] * (1 - w) + ziel[j] * w; f_ = fest[i] * (1 - w) + fest[j] * w; a = k * (z - x) - d * v + V3(0, -gr * s.gr, 0); v = v + a * dt; x = x + v * dt; q = x - f_; q = s._kegel(q, z - f_); ql = np.linalg.norm(q); x = f_ + q / ql * l if ql > 1e-9 else x
                if loop: out[-1] = out[0]
                u0 = norm(np.einsum('nji,nj->ni', R[e] / np.linalg.norm(R[e], axis=1, keepdims=True), out - fest)); base = L / l; q = np.stack([zwischen(base, w_) for w_ in u0]); c['rot'][b] = q
    spitze = {}

    # ---- Netz
    def haare_fertig(s): [h.fertig() for h in getattr(s, 'haare', {}).values()]
    def netz(s):
        s.haare_fertig(); t0 = time.time(); V, F, FG, U, C, VN = [], [], [], [], [], []; off = 0; s.gl = list(s.gruppen.values()); summe = sum(g.anteil for g in s.gl); tt = sum(p['m'].tris for p in s.teile); fest = sum(g.fest or 0 for g in s.gl); summe = sum(g.anteil for g in s.gl if not g.fest); zart = sum(p['m'].tris for p in s.teile if p.get('gesicht') or p.get('haar')); frei = max(s.tri[0] - tt + zart, s.koerper_min)
        for gi, g in enumerate(s.gl):
            g.fertig(); A = g.Qa[g.add]; r = np.where(A[:, 0] < 0.5, np.maximum(A[:, 7], A[:, 8]) * np.maximum(1, np.maximum(A[:, 9], A[:, 10])), np.linalg.norm(A[:, 26:29], axis=1) * np.where(A[:, 0] > 1.5, 1, 0.9)); lo = np.minimum(A[:, 1:4], np.where(A[:, :1] < 0.5, A[:, 4:7], A[:, 1:4])) - r[:, None]; hi = np.maximum(A[:, 1:4], np.where(A[:, :1] < 0.5, A[:, 4:7], A[:, 1:4])) + r[:, None]; e = 0.04 * s.gr; vox = g.vox or 0.0085 * s.gr
            v, f = SDF.polygonize(g.f, lo.min(0) - e, hi.max(0) + e, vox, workers=1); ziel = g.fest or int(frei * g.anteil / summe); import fast_simplification as fs
            if len(f) > ziel: v, f = fs.simplify(s._warp(v).astype(np.float32), f.astype(np.int32), target_reduction=1 - ziel / len(f), agg=3); v = s._warp(v.astype(float), True); f = f.astype(np.int64)
            v, n = g.drauf(v, 0.004 * s.gr, 2)
            if g.frei is not None: k = g.frei(v); f = f[~k[f].all(1)]; us = np.unique(f); m_ = np.full(len(v), -1); m_[us] = np.arange(len(us)); v, n, f, kk_ = v[us], n[us], m_[f], k[us]
            if g.frei is not None and g.schnapp and kk_.any(): v[kk_] = g.schnapp(v[kk_]); n[kk_] = g.grad(v[kk_], 0.004 * s.gr)   # Lochrand genau auf die Naht ziehen
            fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); um = (fn * (n[f[:, 0]] + n[f[:, 1]] + n[f[:, 2]])).sum(1) < 0; f = f[:, ::-1] if um.mean() > .5 else f   # nur das ganze Netz drehen: einzelne Dreiecke an scharfen Kanten umzudrehen, risse Lücken
            V.append(v); F.append(f + off); FG.append(np.full(len(f), gi)); U.append(np.zeros((len(v), 2))); C.append(np.ones((len(v), 3))); VN.append(n); off += len(v)
        s.nsdf = off; UV0 = [np.zeros((off, 2))]
        for ti, p in enumerate(s.teile):
            m = p['m']; V.append(m.P); F.append(m.F + off); FG.append(np.full(len(m.F), 1000 + ti)); U.append(m.U); UV0.append(p['uv'] if p.get('uv') is not None else np.zeros((len(m.P), 2))); C.append(m.C); VN.append(norm(m.N)); off += len(m.P)
        s.V, s.F, s.FG, s.U, s.C, s.N = map(np.concatenate, (V, F, FG, U, C, VN)); a = np.linalg.norm(np.cross(s.V[s.F[:, 1]] - s.V[s.F[:, 0]], s.V[s.F[:, 2]] - s.V[s.F[:, 0]]), axis=1); zart = np.array([False] * 1000 + [bool(p.get('gesicht')) for p in s.teile])[np.where(s.FG >= 1000, s.FG, 0)]; k = a > np.where(zart, 1e-9, 1e-7) * s.gr ** 2; s.F, s.FG = s.F[k], s.FG[k]; s.UV0 = np.concatenate(UV0); s.insel = np.array([False] * 1000 + [p.get('uv') is not None for p in s.teile])[np.where(s.FG >= 1000, s.FG, 0)]; s.zeit = {'netz': time.time() - t0}

    def abwickeln(s):
        import xatlas; t0 = time.time(); at = xatlas.Atlas(); co = xatlas.ChartOptions(); co.max_iterations = 2; co.normal_seam_weight = 1.0; co.max_cost = 3.0; Vw = (s._warp(s.V) / s.gr).astype(np.float32); ix = np.arange(len(s.F)); stuecke = [ix[~s.insel], ix[s.insel]]; stuecke = [i for i in stuecke if len(i)]; vs = []; co.use_input_mesh_uvs = True
        for i in stuecke: v, f = np.unique(s.F[i], return_inverse=True); vs.append(v); f = f.reshape(-1, 3).astype(np.uint32); at.add_mesh(Vw[v], f, s.N[v].astype(np.float32), *([s.UV0[v].astype(np.float32)] if s.insel[i[0]] else []))
        po = xatlas.PackOptions(); po.resolution = 1024; po.padding = 3; po.bilinear = True; po.create_image = False; po.bruteForce = False; at.generate(co, po)
        if at.atlas_count > 1: po.resolution = 0; po.texels_per_unit = 0; at.generate(co, po)
        vm, idx, uv, o = [], np.zeros((len(s.F), 3), np.int64), [], 0
        for j, i in enumerate(stuecke): a, b, c = at[j]; assert len(b) == len(i); idx[i] = b.astype(np.int64) + o; vm.append(vs[j][a]); uv.append(c); o += len(a)
        vm, uv = np.concatenate(vm), np.concatenate(uv); s.inseln = at.chart_count
        s.vm = vm.astype(np.int64); s.UV = np.clip(uv.astype(float), 0, 1); s.F = idx.astype(np.int64); s.V, s.N, s.U, s.C = s.V[s.vm], s.N[s.vm], s.U[s.vm], s.C[s.vm]; s.istsdf = s.vm < s.nsdf; s.zeit['uv'] = time.time() - t0

    def feiner(s, n):
        """Jedes Dreieck in n² teilen; Körper auf die wahre Form ziehen und mit Detail heben, harte Teile runden (Phong)."""
        F = s.F; k = [(i, j) for i in range(n + 1) for j in range(n + 1 - i)]; ix = {q: a for a, q in enumerate(k)}; B = np.array([[1 - (i + j) / n, i / n, j / n] for i, j in k]); T = [(ix[i, j], ix[i + 1, j], ix[i, j + 1]) for i in range(n) for j in range(n - i)] + [(ix[i + 1, j], ix[i + 1, j + 1], ix[i, j + 1]) for i in range(n) for j in range(n - 1 - i)]
        lp = lambda A: np.einsum('kc,fcd->fkd', B, A[F]).reshape(-1, A.shape[1]); P, N, UV, C, U = lp(s.V), norm(lp(s.N)), lp(s.UV), lp(s.C), lp(s.U); FF = (np.arange(len(F))[:, None, None] * len(k) + np.array(T)[None]).reshape(-1, 3); G = np.repeat(s.FG, len(T)); PG = np.repeat(s.FG, len(k))
        for gi, g in enumerate(s.gl):
            m = PG == gi; q, nn = g.drauf(P[m], 0.003 * s.gr, 2); h, _ = oberflaeche(g, q, s.gr); P[m] = q + nn * h[:, None] * 0.8; N[m] = nn
        ecke = np.array([not p['rund'] for p in s.teile] or [False]); m = PG >= 1000; m[m] = ~ecke[PG[m] - 1000]
        if m.any():   # Phong-Rundung
            f = np.repeat(np.arange(len(F)), len(k))[m]; b = np.tile(B, (len(F), 1))[m]; X = P[m]; Y = 0
            for c in range(3): v, nv = s.V[F[f, c]], s.N[F[f, c]]; Y = Y + b[:, c:c + 1] * (X - ((X - v) * nv).sum(1, keepdims=True) * nv)
            P[m] = 0.35 * X + 0.65 * Y
        K = np.c_[np.round(np.c_[P / s.gr * 2e4, UV * 2e4]).astype(np.int64), np.round(N * 40).astype(np.int64)]; _, i, inv = np.unique(K, axis=0, return_index=True, return_inverse=True); FF = inv.reshape(-1)[FF]; P, N, UV, PG = P[i], N[i], UV[i], PG[i]; ok = (FF[:, 0] != FF[:, 1]) & (FF[:, 1] != FF[:, 2]) & (FF[:, 0] != FF[:, 2]); FF, G = FF[ok], G[ok]
        # Normalen der Haut aus der gehobenen Fläche, über UV-Nähte hinweg verschmolzen
        m = PG[FF[:, 0]] < 1000; f = FF[m]; q = np.round(P / s.gr * 2e4).astype(np.int64); _, iv = np.unique(q, axis=0, return_inverse=True); iv = iv.reshape(-1); fn = np.cross(P[f[:, 1]] - P[f[:, 0]], P[f[:, 2]] - P[f[:, 0]]); A = np.zeros((iv.max() + 1, 3))
        for c in range(3): np.add.at(A, iv[f[:, c]], fn)
        w = np.unique(f); N[w] = norm(0.75 * norm(A[iv[w]]) + 0.25 * N[w]); return P, N, UV, FF, PG

    def haut_gewichte(s, P, PG, UVidx=None):
        """Gewichte je Punkt (n × Knochen)."""
        W = np.zeros((len(P), len(s.K)), np.float32); ki = {b: i for i, b in enumerate(s.K)}
        for gi, g in enumerate(s.gl):
            m = np.where(PG == gi)[0]
            if not len(m): continue
            w, kn = g.gewichte(P[m], s.weich)
            if g.wfn: w, kn = g.wfn(P[m], w, kn)
            for j, b in enumerate(kn): W[m, ki[b]] += w[:, j]
        H = s.gruppen[s.haut] if s.haut else None
        for ti, p in enumerate(s.teile):
            m = np.where(PG == 1000 + ti)[0]
            if not len(m): continue
            if p['kn'] is None:
                g = s.gruppen[p['weich']] if isinstance(p['weich'], str) else H; A = P[m] if p['weich'] else np.tile(V3(*p['anker']) if p['anker'] is not None else p['m'].P.mean(0), (len(m), 1)); w, kn = g.gewichte(A, s.weich)
                for j, b in enumerate(kn): W[m, ki[b]] += w[:, j]
            elif callable(p['kn']):
                for b, w in p['kn'](P[m]).items(): W[m, ki[b]] += w
            else: W[m, ki[p['kn']]] = 1
        o = np.argsort(-W, axis=1)[:, :4]; w = np.take_along_axis(W, o, 1); w[w < 0.02 * w[:, :1]] = 0; w = w / w.sum(1, keepdims=True); o[w == 0] = 0; return o.astype(np.uint8), w

    def ao(s, P, N, F, PG, strahlen=56):
        import strahlen as TL
        A = TL.ao(P, N, F, weit=0.30 * s.gr, n=strahlen, eps=0.004 * s.gr); return s.aofix(P, PG, A) if s.aofix else A

    def backen(s, n):
        """Farbe, Relief und Glut als Bilder n × n."""
        t0 = time.time(); tid = np.full((n, n), -1, np.int64); B = np.zeros((n, n, 3), np.float32); S3.raster(s.UV, s.F, n, tid, B); y, x = np.where(tid >= 0); t = tid[y, x]; b = B[y, x].astype(float); b = np.maximum(b, 0); b /= b.sum(1, keepdims=True); f = s.F[t]; ip = lambda A: np.einsum('nc,ncd->nd', b, A[f]); P = ip(s.V); N = norm(ip(s.N)); G = s.FG[t]; C = np.ones((len(t), 3)); E = np.zeros((len(t), 3)); ND = N.copy(); AO = np.zeros(len(t))
        e1, e2 = s.V[s.F[:, 1]] - s.V[s.F[:, 0]], s.V[s.F[:, 2]] - s.V[s.F[:, 0]]; d1, d2 = s.UV[s.F[:, 1]] - s.UV[s.F[:, 0]], s.UV[s.F[:, 2]] - s.UV[s.F[:, 0]]; det = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]; det = np.where(np.abs(det) < 1e-14, 1e-14, det); T_ = (e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) / det[:, None]; B_ = (e2 * d1[:, :1] - e1 * d2[:, :1]) / det[:, None]; T_, B_ = T_[t], B_[t]
        for gi, g in enumerate(s.gl):
            m = np.where(G == gi)[0]
            if not len(m): continue
            p, nn = g.drauf(P[m], 0.003 * s.gr, 2); P[m] = p; N[m] = nn; c, D = g.grundfarbe(p, g.saum * 0.06 * s.gr); h, ton = oberflaeche(g, p, s.gr); e = 0.0016 * s.gr; K = np.array([[1, -1, -1], [-1, -1, 1], [-1, 1, -1], [1, 1, 1]], float) * e; dh = sum(k[None] * oberflaeche(g, p + k, s.gr)[0][:, None] for k in K) / (4 * e * e); dh = dh - nn * (dh * nn).sum(1, keepdims=True); ND[m] = norm(nn - 1.15 * dh); c = c * ton
            for fn in g.malen: c = fn(p, c, nn, g)
            C[m] = c
            if g.glut: E[m] = g.glut(p, c, nn, g)
        if s.teile:
            A = stage_atlas(); m = np.where(G >= 1000)[0]; uv = ip(s.U)[m]; q = probe(A[0], uv); r = probe(A[1], uv); vc = np.clip(ip(s.C)[m], 0, 1.6); C[m] = q ** 2.2 * vc * A[2]
            tu = s.U; a1, a2 = tu[s.F[:, 1]] - tu[s.F[:, 0]], tu[s.F[:, 2]] - tu[s.F[:, 0]]; de = a1[:, 0] * a2[:, 1] - a2[:, 0] * a1[:, 1]; de = np.where(np.abs(de) < 1e-12, 1e-12, de); TT = norm((e1 * a2[:, 1:2] - e2 * a1[:, 1:2]) / de[:, None])[t[m]]; BB = norm((e2 * a1[:, :1] - e1 * a2[:, :1]) / de[:, None])[t[m]]; rn = r * 2 - 1; ND[m] = norm(TT * rn[:, :1] - BB * rn[:, 1:2] * 1.0 + N[m] * np.maximum(rn[:, 2:3], 0.3))
            for ti, p in enumerate(s.teile):
                k = np.where(G == 1000 + ti)[0]
                if not len(k): continue
                if p.get('haar'):
                    i = np.searchsorted(m, k); C[k], ND[k], e_ = p['haar'].backen(P[k], N[k], uv[i], vc[i], TT[i], BB[i])
                    if e_ is not None: E[k] = e_
                    continue
                if p['mal']: C[k] = p['mal'](P[k], N[k], C[k]); 
                if p['matt'] != 1: C[k] = C[k] * p['matt']
                if p['glut'] is not None: E[k] = p['glut'](P[k], N[k], C[k]) if callable(p['glut']) else lin(p['glut']) * np.clip(0.4 + 0.6 * C[k].mean(1, keepdims=True) / max(C[k].mean(), 1e-6), 0, 1.3)
        # Umgebungsschatten aus der feinen Fassung, im selben Texturraum
        VP, VN_, VUV, VF, VG = s.fein; ha = min(n, 2048); td = np.full((ha, ha), -1, np.int64); BB2 = np.zeros((ha, ha, 3), np.float32); S3.raster(VUV, VF, ha, td, BB2); aim = np.ones((ha, ha)); yy, xx = np.where(td >= 0); aim[yy, xx] = np.clip((np.clip(BB2[yy, xx], 0, 1) * s.aov[VF[td[yy, xx]]]).sum(1), 0, 1); aim = dehnen(aim[..., None], td >= 0, 6)[..., 0]; AO = aim[(y * ha // n), (x * ha // n)]
        C = np.clip(C, 0.002, 1.0) * (0.30 + 0.70 * AO[:, None] ** 1.1) * (0.93 + 0.09 * N[:, 1:2]); T1 = norm(T_ - N * (T_ * N).sum(1, keepdims=True)); hand = np.sign((np.cross(N, T1) * B_).sum(1, keepdims=True)); B1 = np.cross(N, T1) * np.where(hand == 0, 1, hand); tn = np.stack([(ND * T1).sum(1), -(ND * B1).sum(1), np.maximum((ND * N).sum(1), 0.15)], 1); tn = norm(tn); voll = tid >= 0
        # glTF: v läuft im Bild nach unten; T, B stammen aus derselben Bildachse, darum Grün gedreht
        bild = lambda W, hg: dehnen(np.where(voll[..., None], einsetzen(n, y, x, W), hg), voll, 10); s.farbe = bild(np.clip(C, 0, 1) ** (1 / 2.2), 0.3); s.relief = bild(tn * 0.5 + 0.5, np.array([0.5, 0.5, 1.0])); s.glut = bild(np.clip(E, 0, 1) ** (1 / 2.2), 0.0) if E.max() > 0.01 else None; s.zeit['bild'] = time.time() - t0

    def am_boden(s, clip='Death', ab=0.6, luft=0.0):
        """Wurzel so heben, dass nichts im Boden steckt; ab dem Anteil ab liegt der Körper genau auf."""
        c = s.clips.get(clip)
        if c is None: return
        G1 = np.zeros(len(s.V), int); G1[s.F.ravel()] = np.repeat(s.FG, 3); J, W = s.haut_gewichte(s.V, G1); R, T = s.welt(c); n = len(c['t']); mi = np.empty(n)
        for i in range(n):
            A = np.stack([R[b][i] for b in s.K]); t = np.stack([T[b][i] - R[b][i] @ s.P[b] for b in s.K]); y = np.einsum('nk,nkj,nj->n', W, A[J][:, :, 1, :], s.V) + np.einsum('nk,nk->n', W, t[J][:, :, 1]); mi[i] = np.partition(y, 6)[6]
        p = np.linspace(0, 1, n); w = np.clip((p - ab) / 0.12, 0, 1); h = np.where(mi < luft, luft - mi, (luft - mi) * w * w * (3 - 2 * w)); h = np.convolve(np.pad(h, 2, 'edge'), [.1, .2, .4, .2, .1], 'valid'); v = c['pos'].get('Root'); v = np.tile(s.ruhe('Root'), (n, 1)) if v is None else v.copy(); v[:, 1] += h; c['pos']['Root'] = v

    def bauen(s, ordner_voll, ordner_kit, tex_voll=None):
        s.netz(); s.abwickeln(); s.federn(); [s.am_boden(*a) for a in getattr(s, 'boden', [])]; s.fein = s.feiner(s.unter); P, N, UV, F, PG = s.fein; t0 = time.time(); s.aov = s.ao(P, N, F, PG); s.zeit['ao'] = time.time() - t0; s.zeit['ecken'] = len(P) / 1000; nv = tex_voll or s.tex * 2; s.backen(nv); from PIL import Image; im = lambda A: Image.fromarray((np.clip(A, 0, 1) * 255 + 0.5).astype(np.uint8)); fa, re, gl = im(s.farbe), im(s.relief), im(s.glut) if s.glut is not None else None
        G1 = np.zeros(len(s.V), int); G1[s.F.ravel()] = np.repeat(s.FG, 3); jp = lambda i, n, q, art='JPEG': _bild(i.resize((n, n), Image.LANCZOS) if i.width != n else i, art, q); J, W = s.haut_gewichte(P, PG); os.makedirs(ordner_voll, exist_ok=True); os.makedirs(ordner_kit, exist_ok=True); z = {}
        z['voll'] = s.export(f'{ordner_voll}/{s.name}.glb', P, N, UV, F, J, W, [jp(fa, nv, 90), jp(re, nv, 88), jp(gl, nv // 2, 88) if gl else None], 'image/jpeg')
        J1, W1 = s.haut_gewichte(s.V, G1); n = s.tex; Fp = s.fuers_spiel(0); us, inv = np.unique(Fp, return_inverse=True); z['pc'] = s.export(f'{ordner_kit}/{s.name}.glb', s.V[us], s.N[us], s.UV[us], inv.reshape(-1, 3), J1[us], W1[us], [jp(fa, n, 84, 'WEBP'), jp(re, n, 80, 'WEBP'), jp(gl, n // 2, 84, 'WEBP') if gl else None], 'image/webp')
        Fq = s.fuers_spiel(1); Vq = einzug(s); us, inv = np.unique(Fq, return_inverse=True); n = s.tex // 2; z['q'] = s.export(f'{ordner_kit}/{s.name}Quest.glb', Vq[us], s.N[us], s.UV[us], inv.reshape(-1, 3), J1[us], W1[us], [jp(fa, n, 82, 'WEBP'), None, jp(gl, n // 2, 80, 'WEBP') if gl else None], 'image/webp'); s.tab = z; lo, hi = P.min(0), P.max(0); s.kasten = [(lo / s.mal).round(4).tolist(), (hi / s.mal).round(4).tolist()]; return z

    def fuers_spiel(s, k):
        """Dreiecke der PC- (0) und Quest-Fassung (1). Augäpfel, Lider, Gesicht, Kopfbedeckung und jedes Schmuckstück werden für sich vereinfacht: so bleiben Augen rund, Ringe ganz und kleine Stücke erhalten."""
        V = s._warp(s.V) / s.gr; F, FG = s.F, s.FG; H = []; A = (s.N, s.UV); z = s.tri[k]; E = getattr(s, 'qeinzeln', None) if k else None; wichtig = lambda p: p.get('auge') or p.get('gesicht')
        if k:   # Kleinteile, die in der Quest-Fassung wegfallen, und Stücke mit festem Budget
            kl = set(getattr(s, 'klein', [])) if isinstance(getattr(s, 'klein', []), (list, set, tuple)) else set(); weg = [1000 + i for i, p in enumerate(s.teile) if not wichtig(p) and (i in kl or p.get('klein') is True or (E is not None and i not in E))]; m = np.isin(FG, weg); F, FG = F[~m], FG[~m]
        for i, p in enumerate(s.teile):
            m = FG == 1000 + i
            if not p.get('auge') or not m.any(): continue
            c, r, b = p['auge']; X = F[m]; X = X[((s.V[X].mean(1) - c) @ b) > -.34 * r]; F, FG = F[~m], FG[~m]; n = int(np.clip((9000, 3000)[k] * r / s.gr, (60, 26)[k], (340, 120)[k])) if not p.get('gesicht') else (420, 150)[k]; H.append(vereinfachen(V, *A, X, n) if len(X) > 1.05 * n else X)
        if k and any(p.get('haar') for p in s.teile):   # Haar mit weniger Ringen je Locke neu verbinden statt vereinfachen
            neu_ = np.full(int(s.vm.max()) + 1 + sum(len(p['m'].P) for p in s.teile), -1); neu_[s.vm] = np.arange(len(s.vm)); o = s.nsdf
            for i, p in enumerate(s.teile):
                m = FG == 1000 + i
                if p.get('haar') and m.any(): H.append(p['haar'].leicht(neu_[o:o + len(p['m'].P)])); F, FG = F[~m], FG[~m]
                o += len(p['m'].P)
        if k and any(p.get('feder') for p in s.teile):   # Federn: Oberseite mit vollem Umriss und wenigen Dreiecken neu verbinden, vereinfacht werden sie zu schmalen Spindeln
            o = s.nsdf; von = s.vm; X_ = []
            for i, p in enumerate(s.teile):
                m = FG == 1000 + i; nu, bd = p.get('feder') or (0, 0)
                if nu and m.any():
                    neu_ = {int(von[v]) - o: int(v) for v in np.unique(F[m])}; R_ = [r for r in range(nu) if r != 1 or nu < 4]; f_ = []
                    for h in ((0, 3 * nu + 3) if bd else (0,)):   # Oberseite, bei Flügeln auch die Unterseite
                        for a, b in zip(R_, R_[1:]): f_ += [(h + 3 * a, h + 3 * a + 2, h + 3 * b), (h + 3 * a + 2, h + 3 * b + 2, h + 3 * b)]
                        f_.append((h + 3 * R_[-1], h + 3 * R_[-1] + 2, h + 3 * nu + 1))
                    if all(v in neu_ for t in f_ for v in t): f_ = np.array([[neu_[v] for v in t] for t in f_]); d_ = (np.cross(s.V[f_[:, 1]] - s.V[f_[:, 0]], s.V[f_[:, 2]] - s.V[f_[:, 0]]) * s.N[f_[:, 0]]).sum(1) < 0; f_[d_] = f_[d_][:, ::-1]; X_.append(f_); F, FG = F[~m], FG[~m]
                    else: s.zeit['feder?'] = s.zeit.get('feder?', 0) + 1
                o += len(p['m'].P)
            if X_: H.append(np.concatenate(X_)); z -= len(H[-1])
        for i, p in enumerate(s.teile):   # Lider und Lidsäume je für sich, sonst laufen sie beim Blinzeln auseinander
            m = FG == 1000 + i
            if p.get('gesicht') and isinstance(p['kn'], str) and p['kn'].startswith('Lid') and m.any(): X = F[m]; F, FG = F[~m], FG[~m]; n = max(24, int(len(X) * (.80, .32)[k])); H.append(vereinfachen(V, *A, X, n) if len(X) > 1.05 * n else X); z -= len(H[-1])
        fein = np.array([g.fein_teil for g in s.gl] + [False] * 1000 + [bool(p.get('gesicht')) for p in s.teile])[np.where(FG >= 1000, FG - 1000 + len(s.gl) + 1000, FG)]
        if fein.any():   # Gesicht aus antlitz.py: eigenes Budget, Mundnaht festhalten
            X = F[fein]; n = int(s.tri[k] * (.42, .40)[k]); H.append(vereinfachen(V, *A, X, n, rand=True, fest=_naht(V, X, FG[fein], s)) if len(X) > 1.05 * n else X); z -= len(H[-1]); F, FG = F[~fein], FG[~fein]
        for i, g in enumerate(s.gl):   # Haube, Helm, Kapuze: Kante am Gesicht nicht ausfransen lassen
            m = FG == i; X = F[m]
            if getattr(g, 'kopfstueck', 0) and len(X): n = int(g.kopfstueck[k]); H.append(vereinfachen(V, *A, X, n) if len(X) > 1.05 * n else X); z -= len(H[-1]); F, FG = F[~m], FG[~m]
        fl = lambda X: np.linalg.norm(np.cross(V[X[:, 1]] - V[X[:, 0]], V[X[:, 2]] - V[X[:, 0]]), axis=1).sum() / 2
        S_ = []; frei_ = 0; ganz = {1000 + i for i in getattr(s, 'fest', [])} if E is None else set()   # Schmuck, Waffen, Blätter: jedes Stück bekommt seinen Anteil, sonst fallen die kleinen zuerst weg
        for i in np.unique(FG[FG >= 1000]):
            X = F[FG == i]; p = s.teile[i - 1000]; e = (E[i - 1000] or len(X)) if E is not None and i - 1000 in E else p.get('eigen', 0)
            S_.append((X, np.sqrt(fl(X)) * len(X) ** .4 * (1.6 if i in ganz else 1), min(e, len(X)) if k and e else 0))
        if S_:
            G_ = F[FG < 1000]; soll = max(z, int(.35 * s.tri[k])); sg = np.sqrt(fl(G_)) if len(G_) else 0; sf = sum(q / len(x) ** .4 for x, q, _ in S_); L_ = np.array([len(x) for x, _, _ in S_]); fx = np.array([e for _, _, e in S_]); Q_ = np.array([q for _, q, _ in S_])
            a = max(min(.62 if len(G_) else 1, sf / (sf + 2.6 * sg + 1e-9)) * soll, fx.sum() + (28, 20)[k] * (fx == 0).sum()); mi = min((28, 20)[k], .7 * a / len(S_)); B_ = np.where(fx > 0, fx, np.maximum(mi, a * Q_ / Q_.sum())); zu = fx > 0
            for _ in range(6): zu = zu | (B_ >= L_); B_ = np.where(B_ >= L_, L_, B_); frei = a - B_[zu].sum(); B_ = np.where(zu, B_, np.maximum(mi, B_ * max(frei, 1) / max(B_[~zu].sum(), 1)))
            H.append(vereinfachen(V, *A, np.concatenate([x for x, _, _ in S_]), 0, [(l, int(min(l, b))) for l, b in zip(L_, B_)], treu=(.03, .085)[k])); z = soll - len(H[-1]); F, FG = G_, FG[FG < 1000]
            if not len(F): return np.concatenate(H)
        z = max(z, int((.30, .36)[k] * s.tri[k])); H.insert(0, vereinfachen(V, *A, F, z, uvg=(0, 1.8)[k]) if len(F) > (1.08 if k == 0 else 1) * z else F); s.zeit['anteile' + 'pq'[k]] = [len(h) for h in H]; return np.concatenate(H)

    def export(s, pfad, P, N, UV, F, J, W, bilder, mime):
        f_ = 1.0 / s.mal; P = P * f_
        from gltf import GLB; g = ding.SchlankGLB('Runenwaechter Stages'); tx = [g.textur(b, mime, name=n) if b else None for b, n in zip(bilder, ('Farbe', 'Relief', 'Glut'))]; m = g.material(s.mat, rough=0.82, base_tex=tx[0], normal_tex=tx[1]); 
        if tx[2] is not None: g.j['materials'][m]['emissiveTexture'] = {'index': tx[2]}; g.j['materials'][m]['emissiveFactor'] = [1.0, 1.0, 1.0]
        A = {'POSITION': g.acc(P.astype(np.float32), target=34962, minmax=True), 'NORMAL': g.acc(norm(N).astype(np.float32), target=34962), 'TEXCOORD_0': g.acc(UV.astype(np.float32), target=34962)}; b4 = lambda a: g.acc(a, 5121, False, 34962)
        A['JOINTS_0'] = b4(J.astype(np.uint8)); w = np.round(W * 255); w[:, 0] += 255 - w.sum(1); A['WEIGHTS_0'] = GLB.acc(g, w.astype(np.uint8), 5121, True, 34962); i = g.acc(F.ravel().astype(np.uint32), 5125 if len(P) > 65535 else 5123, target=34963); g.j['meshes'].append({'name': s.name, 'primitives': [{'attributes': A, 'indices': i, 'material': m}]}); me = len(g.j['meshes']) - 1
        kn = [g.node(b, t=s.ruhe(b) * f_) for b in s.K]; ix = {b: i for i, b in enumerate(s.K)}
        for b in s.K:
            if s.E[b]: g.add_child(kn[ix[s.E[b]]], kn[ix[b]])
        g.j['scenes'][0]['nodes'].append(kn[0]); ibm = []
        for b in s.K: X = np.eye(4); X[:3, 3] = -s.P[b] * f_; ibm.append(X.T.reshape(-1))
        g.node(s.name, me, skin=g.skin(kn, ibm, skeleton=kn[0]), root=True)
        from gltf import qfix
        for nm, c in s.clips.items():
            t = c['t']; ch = []
            for b in s.K:
                q = c['rot'].get(b)
                if q is not None and np.abs(q - q[0]).max() > 1e-5: ch.append((kn[ix[b]], 'rotation', t, qfix(list(q))))
                elif q is not None and abs(q[0][3]) < 0.999999: ch.append((kn[ix[b]], 'rotation', t[[0, -1]], [q[0], q[0]]))
                for d, art in ((c['pos'], 'translation'), (c['scl'], 'scale')):
                    v = d.get(b)
                    if v is not None and np.abs(v - (s.ruhe(b) if art == 'translation' else 1)).max() > 1e-6 * s.gr: ch.append((kn[ix[b]], art, t, list(v * (f_ if art == 'translation' else 1))))
            g.animation(nm, ch)
        g.save(pfad); return dict(tri=int(len(F)), punkte=int(len(P)), kb=round(os.path.getsize(pfad) / 1024))


def _bild(i, art, q): b = io.BytesIO(); i.convert('RGB').save(b, art, quality=q, **({'method': 5} if art == 'WEBP' else {'subsampling': 0})); return b.getvalue()
def einsetzen(n, y, x, W): A = np.zeros((n, n, W.shape[1])); A[y, x] = W; return A
def dehnen(A, m, px):
    from scipy.ndimage import distance_transform_edt as edt; d, (i, j) = edt(~m, return_indices=True); k = (d > 0); B = A.copy(); B[k] = A[i[k], j[k]]; return B
_AT = {}
def stage_atlas():
    if not _AT:
        import stage; from PIL import Image; p = f'{os.path.dirname(os.path.dirname(os.path.abspath(stage.__file__)))}/Texturen/{stage.PFX}_'; _AT['f'], _AT['r'] = (np.asarray(Image.open(p + n + '.png').convert('RGB'), np.float32) / 255 for n in ('Farbe', 'Relief'))
    return _AT['f'], _AT['r'], 1.0
def probe(T, uv): h, w = T.shape[:2]; x = (uv[:, 0] % 1) * w - 0.5; y = np.clip(uv[:, 1], 0, 1) * h - 0.5; x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = (x - x0)[:, None], (y - y0)[:, None]; g = lambda i, j: T[np.clip(j, 0, h - 1), i % w]; return (g(x0, y0) * (1 - fx) + g(x0 + 1, y0) * fx) * (1 - fy) + (g(x0, y0 + 1) * (1 - fx) + g(x0 + 1, y0 + 1) * fx) * fy


def geteilt(w, V, F, FG, ziel, gesicht, leicht=False):
    """Gesicht (Gruppen und Teile mit Kennzeichen) und Rest getrennt vereinfachen, damit feine Züge ihre Dreiecke behalten.
    leicht: Haare nicht vereinfachen (dabei fielen ganze Strähnen weg), sondern mit weniger Ringen je Locke neu verbinden."""
    H = []
    if leicht and hasattr(w, 'C0'): m = verdeckt(w, F, FG); F, FG = F[~m], FG[~m]
    if leicht and any(p.get('haar') for p in w.teile):
        neu = np.full(int(w.vm.max()) + 1 + sum(len(p['m'].P) for p in w.teile), -1); neu[w.vm] = np.arange(len(w.vm)); o = w.nsdf; weg = np.zeros(len(F), bool)
        for i, p in enumerate(w.teile):
            m = FG == 1000 + i
            if p.get('haar') and m.any(): H.append(p['haar'].leicht(neu[o:o + len(p['m'].P)])); weg |= m
            o += len(p['m'].P)
        F, FG = F[~weg], FG[~weg]; ziel = max(ziel - sum(map(len, H)), gesicht + 8500)
    if leicht:   # kleine runde Teile (Brillen) für sich vereinfachen, sonst werden sie eckig
        for i, p in enumerate(w.teile):
            m = FG == 1000 + i
            if p.get('eigen') and m.sum() > p['eigen']: H.append(vereinfachen(V, w.N, w.UV, F[m], p['eigen'])); F, FG = F[~m], FG[~m]
    if leicht:   # Kopfschmuck (Kronen, Helme, Blätter) Stück für Stück, sonst schrumpft er zu Stäbchen: große Stücke bekommen mehr, zusammen höchstens KOPFTEILE
        S_ = []
        for i, p in enumerate(w.teile):
            if p.get('gesicht') or p.get('haar') or p.get('eigen') or p['kn'] not in ('Head', 'Body'): continue
            m = FG == 1000 + i; X = F[m]
            if p['kn'] == 'Body' and (not hasattr(w, 'C0') or not len(X) or np.linalg.norm((V[X].mean((0, 1)) - w.C0 / w.gr) * [1, 0, 1]) * w.gr > .12 or V[X].mean((0, 1))[1] * w.gr < w.C0[1] - .42 * getattr(w, 'kk', 1)): continue   # Kragen und Halsreif gehören dazu
            if len(X): e = V[X] * w.gr; q = np.linalg.norm(np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]), axis=1).sum() / 2; S_.append((X, min(len(X), max(8, 700 * np.sqrt(q) - 12)))); F, FG = F[~m], FG[~m]
        for i, p in enumerate(w.teile):   # Lider und ihre Säume bleiben ganz: sie bewegen sich gegeneinander, vereinfacht klaffen sie beim Blinzeln
            m = FG == 1000 + i
            if p.get('gesicht') and isinstance(p['kn'], str) and p['kn'].startswith('Lid') and 0 < m.sum() <= 520: H.append(F[m]); ziel -= int(m.sum()); F, FG = F[~m], FG[~m]
        if hasattr(w, 'C0'):   # geformter Kopfschmuck (Kopftuch, Hörner, Helm, Kobra): eigenes Budget je Stück
            k_ = getattr(w, 'kk', 1) / w.gr
            for i, g in enumerate(w.gl):
                m = FG == i; X = F[m]
                if g.fein_teil or not len(X) or np.mean((np.linalg.norm(V[X].mean(1) - w.C0 / w.gr, axis=1) < .56 * k_) & (V[X].mean(1)[:, 1] > w.C0[1] / w.gr - .22 * k_)) < .6: continue
                e = V[X] * w.gr; q = np.linalg.norm(np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]), axis=1).sum() / 2; z_ = int(min(1300, 950 * np.sqrt(q))); H.append(vereinfachen(V, w.N, w.UV, X, z_) if len(X) > 1.05 * z_ else X); ziel = max(ziel - len(H[-1]), gesicht + 8000); F, FG = F[~m], FG[~m]
        if S_: k_ = min(1, KOPFTEILE / sum(b for _, b in S_)); H.append(vereinfachen(V, w.N, w.UV, np.concatenate([x for x, _ in S_]), 0, [(len(x), max(8, int(b * k_))) for x, b in S_])); ziel = max(ziel - len(H[-1]), gesicht + 8000)
    ist = np.array([g.fein_teil for g in w.gl] + [False] * 1000 + [bool(p.get('gesicht')) for p in w.teile]); ix = np.where(FG >= 1000, FG - 1000 + len(w.gl) + 1000, FG); m = ist[ix]; A, B = F[m], F[~m]; za = min(gesicht, len(A)); zb = ziel - za
    fest = _naht(V, A, FG[m], w) if leicht and len(A) else None
    if leicht and len(B):   # Schmuck, Panzer, Kragen, Bänder am Körper: jedes Stück für sich und nur so weit, wie seine Form es verträgt, sonst zerfallen Schulterplatten und Federn zu Splittern
        GB = FG[~m]; fl = lambda X: (lambda e: np.linalg.norm(np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]), axis=1).sum() / 2)(V[X] * w.gr); S_ = [X for X in (B[GB == i] for i in np.unique(GB[GB >= 1000])) if len(X)]
        if S_:
            G_ = B[GB < 1000]; sg = np.sqrt(fl(G_)) if len(G_) else 0; q = np.array([np.sqrt(fl(X)) for X in S_]); Q_ = q * np.array([len(X) for X in S_]) ** .4; a = max(min(KOERPERTEILE if len(G_) else 1, q.sum() / (q.sum() + 2.6 * sg + 1e-9)) * zb, 18 * len(S_)); B_ = np.maximum(min(18, .7 * a / len(S_)), a * Q_ / Q_.sum())
            H.append(vereinfachen(V, w.N, w.UV, np.concatenate(S_), 0, [(len(X), int(min(len(X), b))) for X, b in zip(S_, B_)], treu=.075)); zb = max(zb - len(H[-1]), int(.38 * zb)); B = G_; w.zeit['koerperq'] = len(S_), len(H[-1]), zb
    return np.concatenate([vereinfachen(V, w.N, w.UV, X, z, rand=r, fest=f) if len(X) > 1.05 * z else X for X, z, r, f in ((A, za, leicht, fest), (B, zb, False, None)) if len(X)] + H)


def verdeckt(w, F, FG):
    """Dreiecke, die nie zu sehen sind, weil dicht darüber ein Stück desselben Knochens liegt (Panzer unter dem Schulterkragen, Futter des Kragens). Sie kosten sonst Dreiecke
    und stechen nach dem Vereinfachen durch. Gesicht und Haar bleiben unberührt."""
    if not hasattr(w, '_verd'):
        from embreex import rtcore_scene as rtcs; from embreex.mesh_construction import TriangleMesh
        G1 = np.zeros(len(w.V), int); G1[w.F.ravel()] = np.repeat(w.FG, 3); J, W_ = w.haut_gewichte(w.V, G1); A = w.V[w.F]; m = A.mean(1); N = norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]) + 1e-12); K_ = np.zeros((len(w.V), len(w.K)), np.float32); [np.add.at(K_, (np.arange(len(J)), J[:, c]), W_[:, c]) for c in range(J.shape[1])]; K_ = K_[w.F].mean(1)
        fein = np.array([g.fein_teil for g in w.gl] + [False] * 1000 + [bool(p.get('gesicht') or p.get('haar')) for p in w.teile]); ix = np.where(w.FG >= 1000, w.FG - 1000 + len(w.gl) + 1000, w.FG); weg = ~fein[ix]
        sc = rtcs.EmbreeScene(); TriangleMesh(sc, A.astype(np.float32)); n = 48; k = np.arange(n) + .5; ph = TAU * k * .61803398875; z = np.sqrt(1 - k / n * .985); q = np.sqrt(1 - z * z); X = norm(np.cross(np.where(np.abs(N[:, :1]) > .9, [0, 1.0, 0], [1.0, 0, 0]), N)); Y = np.cross(N, X); O = (m + N * .0012 * w.gr).astype(np.float32); g = np.nonzero(weg)[0]
        for i in range(n):
            if not len(g): break
            D = (X[g] * np.cos(ph[i]) * q[i] + Y[g] * np.sin(ph[i]) * q[i] + N[g] * z[i]).astype(np.float32); h = sc.run(O[g], D, query='INTERSECT'); ok = h >= 0; d = np.full(len(g), 9.0); hm = h[ok]; nn = N[hm]; s = (nn * D[ok]).sum(1); d[ok] = np.abs(((A[hm, 0] - O[g][ok]) * nn).sum(1) / np.where(np.abs(s) < 1e-6, 1e-6, s)); ok[ok] = np.minimum(K_[hm], K_[g[ok]]).sum(1) > .86; g = g[ok & (d < .085 * w.gr)]
        weg = np.zeros(len(w.F), bool); weg[g] = True; _, i = np.unique(np.round(w.V * 1e6).astype(np.int64), axis=0, return_inverse=True); i = i.reshape(-1)[w.F]; off = np.zeros(i.max() + 1, bool); off[i[~weg].ravel()] = True; w._verd = {tuple(f) for f in w.F[weg & ~off[i].any(1)].tolist()}
    return np.fromiter((tuple(f) in w._verd for f in F.tolist()), bool, len(F))


def einzug(w):
    """Quest-Fassung: Körperflächen, die dicht unter einem Kragen, Gurt oder Panzer liegen, etwas nach innen nehmen; die gröbere Decke darüber ließe sie sonst durchstechen."""
    from embreex import rtcore_scene as rtcs; from embreex.mesh_construction import TriangleMesh
    G1 = np.zeros(len(w.V), int); G1[w.F.ravel()] = np.repeat(w.FG, 3); g = np.nonzero(w.istsdf & np.isin(G1, [i for i, g_ in enumerate(w.gl) if not g_.fein_teil]))[0]
    if not len(g): return w.V
    J, W_ = w.haut_gewichte(w.V, G1); K = np.zeros((len(w.V), len(w.K)), np.float32); [np.add.at(K, (np.arange(len(J)), J[:, c]), W_[:, c]) for c in range(J.shape[1])]
    sc = rtcs.EmbreeScene(); A = w.V[w.F]; TriangleMesh(sc, A.astype(np.float32)); N = norm(w.N[g]).astype(np.float32); O = (w.V[g] + N * .0004 * w.gr).astype(np.float32); h = sc.run(O, N, query='INTERSECT'); ok = h >= 0; d = np.full(len(g), 9.0); f = w.F[h[ok]]; n = np.cross(A[h[ok], 1] - A[h[ok], 0], A[h[ok], 2] - A[h[ok], 0]); s = (n * N[ok]).sum(1)
    d[ok] = np.abs(((A[h[ok], 0] - O[ok]) * n).sum(1) / np.where(np.abs(s) < 1e-12, 1e-12, s)); gut = (w.FG[h[ok]] != G1[g[ok]]) & (np.minimum(K[f].mean(1), K[g[ok]]).sum(1) > .7); d[ok] = np.where(gut, d[ok], 9.0); o = np.clip(.0115 * w.gr - d, 0, .0080 * w.gr)
    V = w.V.copy(); V[g] -= N * o[:, None]
    for i, p in enumerate(w.teile):   # Augäpfel eine Spur vor: die gröbere Haut am Augenwinkel schneidet sonst Zacken hinein
        if p.get('auge') and not hasattr(w, 'C0'): V[G1 == 1000 + i] += norm(V3(*p['auge'][2])) * p['auge'][1] * .06 / w.gr
    return V


def _naht(V, F, FG, w):
    """Punkte der Gesichtsteile, die am offenen Rand der Haut anliegen (Mund im Ausschnitt): festhalten, sonst wird die Naht beim Vereinfachen zur Sehne und klafft."""
    h = F[FG < 1000]; t = F[FG >= 1000]
    if not len(h) or not len(t): return None
    q = np.unique(h); _, i = np.unique(np.round(V[q] * 1e6).astype(np.int64), axis=0, return_inverse=True); K = np.zeros(q.max() + 1, int); K[q] = i.reshape(-1); G = K[h]; G = G[(G[:, 0] != G[:, 1]) & (G[:, 1] != G[:, 2]) & (G[:, 0] != G[:, 2])]; r = np.zeros(G.max() + 1, int); r[K[q]] = q
    E, n = np.unique(np.sort(np.concatenate([G[:, [0, 1]], G[:, [1, 2]], G[:, [2, 0]]]), 1), axis=0, return_counts=True); E = E[n == 1]
    if not len(E): return None
    from scipy.spatial import cKDTree; a, b = V[r[E[:, 0]]], V[r[E[:, 1]]]; x = np.linspace(0, 1, 5)[:, None, None]; L = (a * (1 - x) + b * x).reshape(-1, 3); t = np.unique(t); d, _ = cKDTree(L).query(V[t]); f = np.zeros(len(V), np.uint8); f[t[d < NAHT]] = 1; return f


NAHT = .0030


KOPFTEILE = 3400; KOERPERTEILE = .60
def vereinfachen(P, N, UV, F, ziel, liste=None, rand=False, fest=None, treu=0, uvg=0):
    """rand: offene Ränder festhalten (Naht zwischen Haut und Mund), sonst klaffen sie auseinander."""
    d = tempfile.mkdtemp(); liste is not None and np.array(liste, np.uint32).tofile(f'{d}/l'); fest is not None and fest.tofile(f'{d}/f'); np.c_[P, N, UV].astype(np.float32).tofile(f'{d}/v'); F.astype(np.uint32).tofile(f'{d}/i'); subprocess.run(['node', f'{HIER}/verein.mjs', d, str(ziel)] + (['rand'] if rand else [''] if treu else []) + ([str(treu)] if treu else []), check=True, env={**os.environ, 'MESHOPT': MESHOPT, 'UVG': str(uvg or '')}); o = np.fromfile(f'{d}/o', np.uint32).reshape(-1, 3).astype(np.int64)
    import shutil; shutil.rmtree(d); return o


# ------------------------------------------------------------------ Drehungen
def achsen(blick, neig=0.0):
    b = norm(V3(*blick)); o = norm(np.cross([0, 1, 0], b) if abs(b[1]) < 0.9 else V3(1, 0, 0)); u = np.cross(b, o); a = np.radians(neig); return b, o * np.cos(a) + u * np.sin(a), u * np.cos(a) - o * np.sin(a)
def quats(e):
    r = np.radians(np.atleast_2d(e)) / 2; c, s = np.cos(r), np.sin(r); z = np.zeros(len(r)); X = np.stack([s[:, 0], z, z, c[:, 0]], 1); Y = np.stack([z, s[:, 1], z, c[:, 1]], 1); Z = np.stack([z, z, s[:, 2], c[:, 2]], 1); return qm(qm(Y, X), Z)
def qm(a, b): x, y, z, w = a.T; X, Y, Z, W = b.T; return np.stack([w * X + x * W + y * Z - z * Y, w * Y - x * Z + y * W + z * X, w * Z + x * Y - y * X + z * W, w * W - x * X - y * Y - z * Z], 1)
def rm(q): x, y, z, w = q.T; return np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], 1).reshape(-1, 3, 3)
def zwischen(a, b): c = np.cross(a, b); q = np.array([*c, 1 + a @ b]); n = np.linalg.norm(q); return q / n if n > 1e-6 else np.array([0, 0, 1.0, 0])
def weichkurve(T, V, t, schleife=False):
    """Kubische Kurve ohne Überschwinger durch die Posen."""
    n = len(T); d = np.diff(V, axis=0) / np.diff(T)[:, None]; m = np.zeros_like(V)
    for i in range(1, n - 1): a, b = d[i - 1], d[i]; m[i] = np.where(a * b > 0, 2 * a * b / np.where(np.abs(a + b) < 1e-9, 1e-9, a + b), 0)
    if schleife: a, b = d[-1], d[0]; m[0] = m[-1] = np.where(a * b > 0, 2 * a * b / np.where(np.abs(a + b) < 1e-9, 1e-9, a + b), 0)
    i = np.clip(np.searchsorted(T, t, 'right') - 1, 0, n - 2); h = np.diff(T)[i]; u = ((t - T[i]) / h)[:, None]; h = h[:, None]; return V[i] * (2 * u ** 3 - 3 * u ** 2 + 1) + m[i] * h * (u ** 3 - 2 * u ** 2 + u) + V[i + 1] * (3 * u ** 2 - 2 * u ** 3) + m[i + 1] * h * (u ** 3 - u ** 2)

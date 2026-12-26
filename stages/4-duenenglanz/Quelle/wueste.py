"""Bauteile der Wüste: behauene Quader mit abgeschlagenen Kanten, Quadermauern, eingemeißelte Zeichen, Friese, Hohlkehlen, Säulen,
Relieffiguren, Flügelsonne, Bildwerke aus Abstandsfeldern, Feuer und Sandwehen. Alles in den Stufen voll, pc, pcf, q, qf."""
import numpy as np
import mapbox_earcut as earcut
import ding, os
from teile import *
from natur import *
from gestein import *
from asset import Motion
import glyphen as Z
import wesen as WE
HELLS, ST, OCKER, ROT, TIEF = '#f6dcab', '#ecc48a', '#d8a062', '#bc7046', '#8a5a3e'      # Sandstein von hell nach dunkel
SANDF, SANDH = '#eac48a', '#f8dca8'; LAPIS, TUERKIS, KARNEOL, CREME_, NACHTS, GRANIT = '#2c56c0', '#2cbcab', '#d6482e', '#f8ecd0', '#20305e', '#c07a66'
STEINE = ['#ecc48a', '#f3d3a0', '#e2b478', '#d8a468', '#f0cc94']; PALETTE = [LAPIS, GOLD, TUERKIS, KARNEOL, GOLD, CREME_]
A = lambda *p: np.array(p, float)
# Schmuckstücke mit Gesicht, Bemalung oder Schrift: die Quest bekommt aus der Nähe die Form der PC-Fassung, damit nichts davon verschwindet
QUEST_FEIN = set('Hallensaeule Saeule Goldsarg Goldmaske Anubis Bastet Sternkarte Totenbuch Lotuslaterne Skarabaeus Sonnenscheibe Kelch Sonnenzeichen Trank_Ganz Kanopen'.split()) if not os.environ.get('OHNE_FEIN') else set()
_modell = modell
def modell(name, *a, **k):
    dek = _modell(name, *a, **k)
    def f(fn):
        if name not in QUEST_FEIN: return dek(fn)
        def g(d):
            if S.art != 'q': return fn(d)
            q = S.q; S.art, S.q = 'pc', ding.STUFEN['pc'][0]
            try: return fn(d)
            finally: S.art, S.q = 'q', q
        dek(g); return fn
    return f
def rng(s): return np.random.default_rng(s)
def seg(voll, pc, q, pcf=None, qf=None): n = je(voll=voll, pc=pc, q=q, pcf=pcf or max(4, q - 2), qf=qf or max(3, (pcf or q) - 2)); return n / max(S.q, 1e-6) / (0.72 if S.spar and S.q > 0.5 else 1)
def ohne_unten(m, y=0.004, grenze=-0.9): k = (m.N[m.F][:, :, 1] < grenze).all(1) & (m.P[m.F][:, :, 1] < y).all(1); m = m.kopie(); m.F = m.F[~k]; m.K = m.K[~k]; return m
def edel(c): return c in (GOLD, GOLD2)
def lack(c): return ('metall', 1.0) if edel(c) else ('email', 0.3)      # Stoff und Glanz zu einer Schmuckfarbe


# ------------------------------------------------------------------ Quader und Flächen
def _bahn(gr): return je(voll=np.clip(gr / 4, 0.20, 0.55), pc=np.clip(gr / 2.4, 0.32, 1.3), q=np.clip(gr / 1.2, 0.5, 4.0), pcf=max(0.6, gr * 1.2), qf=max(0.6, gr * 1.5))


def block(sx, sy, sz, seed=1, c=ST, f=0.02, ab=3, stoff='stein', ohne='', rau=0.0035, streu=0.08, kante=0.24, g=0.0, bahn=None, lf=False, fein=1.0, kerbe=2.4, dunkel=0.0):
    """Behauener Quader, Mitte im Ursprung: gefaste Kanten, abgeschlagene Ecken, liegende Schichtung. ohne = Seiten, die niemand sieht ('-y -z')."""
    H = A(sx, sy, sz) / 2; r = rng(seed); art = S.art; f = min(f, H.min() * 0.9); f0 = f
    if fern() or (art == 'q' and not lf): f = 0.0; ab = 0
    bs = 2 if art == 'voll' and fein > 0.6 else 1; b_ = bahn or _bahn(2 * H.max()); sk = STREIFEN[stoff][3] / b_; T = []; ton_ = 1 + r.uniform(-streu, streu); u0, v0 = r.uniform(0, 9), int(r.integers(0, 40))
    def linien(h, quer):
        i = h - f; p = [np.linspace(-i, i, 2)] if f else [np.array([-h, h])]
        if quer: k = np.arange(1, int(np.ceil(2 * h / b_))) * b_ - h; p.append(k[(k > -i + 0.02 * h) & (k < i - 0.02 * h)])
        elif art == 'voll': n = int(max(1, np.ceil(2 * i / (b_ * 1.25 / fein)))); p.append(np.linspace(-i, i, n + 1))
        if art == 'voll' and f and fein > 0.6: p += [np.array([s * (h - q * f) for s in (-1, 1) for q in (2.6, 5.5) if q * f < h * 0.7])]
        a = np.unique(np.round(np.concatenate(p), 6))
        if f: th = np.tan(np.linspace(np.pi / 4, 0, bs + 1))[:-1] * f; a = np.concatenate([-i - th, a, (i + th[::-1])])
        return a
    CH = []
    for _ in range(ab):
        q = r.choice([-1.0, 1.0], 3); w = r.permutation(3); q[w[0]] *= r.uniform(0.08, 0.55); q = q / np.linalg.norm(q); CH.append((q, np.abs(q) @ H - f0 * r.uniform(0.7, 1.9) * (kerbe if art == 'voll' else kerbe * 0.9)))
    for a in range(3):
        l, q = (0, 1) if a == 2 else (2, 1) if a == 0 else ((0, 2) if H[0] >= H[2] else (2, 0))
        for s in (-1, 1):
            if f"{'-' if s < 0 else '+'}{'xyz'[a]}" in ohne: continue
            gl, gq = linien(H[l], False), linien(H[q], True); L, Q = np.meshgrid(gl, gq, indexing='ij'); p = np.zeros(L.shape + (3,)); p[..., a] = s * H[a]; p[..., l] = L; p[..., q] = Q; p = p.reshape(-1, 3); hell = np.ones(len(p))
            if f: k = np.clip(p, -(H - f), H - f); e = p - k; N = e / np.linalg.norm(e, axis=1, keepdims=True); P = k + N * f; hell = 1 + kante * (1 - np.abs(N[:, a])) * 3.4
            else: P = p; N = np.zeros_like(p); N[:, a] = s
            u, v = P[:, l].copy(), P[:, q] + H[q]
            for n_, off in CH:
                d = P @ n_ - off; i = d > 0
                if i.any(): P[i] = P[i] - n_ * d[i, None]; w = np.clip(d[i] / (f0 * 0.6), 0, 1)[:, None]; N[i] = norm(N[i] * (1 - w) + n_ * w); hell[i] += 0.16 * w[:, 0]
            if art == 'voll' and rau: P = P + N * (rauschen(P, 5.0, seed + 1, 2) * rau)[:, None]
            F = bau._gitter(len(gl), len(gq)); C = np.repeat((hell * ton_ * (1.05 if a == 1 and s > 0 else 0.86 if a == 1 else 1.0))[:, None], 3, 1); m = M(P, N, uv(stoff, u, v + v0 * 2 * b_, u0 + 0.31 * a + 0.17 * s, sk), C, np.full(len(P), g), F)
            if np.einsum('ij,ij->', np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]), N[F].sum(1)) < 0: m.F = F[:, ::-1]
            T.append(m)
    m = sum(T, M())
    if dunkel: m.C = m.C * (1 - dunkel * np.clip(0.5 - (m.P[:, 1:2] + H[1]) / (2 * H[1]), 0, 0.5) * 2)
    return m.f(c)


def feld4(p00, p10, p11, p01, stoff='stein', c=ST, bahn=None, nu=None, g=0.0, streu=0.04, seed=1, u0=None):
    """Ebenes Viereck (unten links, unten rechts, oben rechts, oben links), waagerecht an den Texturbahnen geteilt; Vorderseite gegen den Uhrzeigersinn."""
    P4 = [np.asarray(p, float) for p in (p00, p10, p11, p01)]; h = (np.linalg.norm(P4[3] - P4[0]) + np.linalg.norm(P4[2] - P4[1])) / 2; w = max(np.linalg.norm(P4[1] - P4[0]), np.linalg.norm(P4[2] - P4[3])); b_ = bahn or _bahn(max(w, h)); r = rng(seed); v = np.unique(np.round(np.r_[np.arange(0, h, b_), h], 6))
    if len(v) > 2 and v[-1] - v[-2] < 0.02 * b_: v = np.delete(v, -2)
    n = nu or je(voll=max(1, int(w / 0.5)), pc=1, q=1); U, V = np.meshgrid(np.linspace(0, 1, n + 1), v / h, indexing='ij'); q = lambda a: a[..., None]; P = (q((1 - U) * (1 - V)) * P4[0] + q(U * (1 - V)) * P4[1] + q(U * V) * P4[2] + q((1 - U) * V) * P4[3]).reshape(-1, 3)
    e0 = P4[1] - P4[0] if np.linalg.norm(P4[1] - P4[0]) > 1e-6 else P4[2] - P4[3]; e1 = P4[3] - P4[0] if np.linalg.norm(P4[3] - P4[0]) > 1e-6 else P4[2] - P4[1]; N = np.repeat(norm(np.cross(e0, e1)[None]), len(P), 0); t = norm(e0[None])[0]; F = bau._gitter(n + 1, len(v))
    m = M(P, N, uv(stoff, (P - P4[0]) @ t, (V * h).ravel(), r.uniform(0, 9) if u0 is None else u0, STREIFEN[stoff][3] / b_), np.full((len(P), 3), 1 + r.uniform(-streu, streu)), np.full(len(P), g), F)
    if (np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]) * N[F[:, 0]]).sum() < 0: m.F = F[:, ::-1]
    return m.f(c)
def tafel(w, h, stoff='stein', c=ST, bahn=None, z=0.0, **k): return feld4((-w / 2, 0, z), (w / 2, 0, z), (w / 2, h, z), (-w / 2, h, z), stoff, c, bahn, **k)


def quaderwand(w, h, reihen, feld, seed=1, farben=STEINE, t=0.10, f=0.016, x0=None, frei=None, neig=0.0, ab=1, mobil='mauer', cm=ST, fein=0.45, fuge=0.004, grob=False):
    """Sichtseite einer Quadermauer (xy, Unterkante y = 0, Vorderseite +z). Im Handyspiel eine Fläche mit gemaltem Mauerwerk.
    grob: auch im PC-Spiel gemalt (Rück- und Schmalseiten). frei(x0, x1, y0, y1) → Liste freier Teilstücke, damit Türen ausgespart bleiben. neig = Rücksprung je Meter Höhe."""
    r = rng(seed); L = -w / 2 if x0 is None else x0; rh = h / reihen; out = M(); fr = frei or (lambda a, b, c, d: [(a, b, c, d)])
    if S.art in ('q', 'qf', 'pcf') or grob and S.art == 'pc':
        for i in range(reihen) if frei else [0]:
            y0, y1 = (i * rh, (i + 1) * rh) if frei else (0, h)
            for a, b, c0, d in fr(L, L + w, y0, y1): out = out + feld4((a, c0, -c0 * neig), (b, c0, -c0 * neig), (b, d, -d * neig), (a, d, -d * neig), mobil, cm, 3 * rh, 1, streu=0, u0=0.13 * seed + (a - L) / (STREIFEN[mobil][2] * 3 * rh / STREIFEN[mobil][3]))
        return out
    if S.art in ('voll', 'pc'): out = out + sum((feld4((a, c0, -t * 0.5 - c0 * neig), (b, c0, -t * 0.5 - c0 * neig), (b, d, -t * 0.5 - d * neig), (a, d, -t * 0.5 - d * neig), 'weiss', TIEF, (d - c0) * 1.01, 1) for i in (range(reihen) if frei else [0]) for a, b, c0, d in fr(L + 0.02, L + w - 0.02, i * rh, (i + 1) * rh if frei else h)), M())   # dunkler Grund hinter den Fugen
    for i in range(reihen):
        n = max(1, int(round(w / feld))); b = r.uniform(0.72, 1.28, n + i % 2)
        if i % 2: b[0] *= 0.5; b[-1] *= 0.5
        xs = L + np.r_[0, np.cumsum(b)] / b.sum() * w
        for a, e in zip(xs[:-1], xs[1:]):
            for a1, e1, y0, y1 in fr(a, e, i * rh, (i + 1) * rh):
                if e1 - a1 < 0.02: continue
                s = int(r.integers(1e8)); vor = r.uniform(-0.5, 1) * f * 0.8; ym = (y0 + y1) / 2; out = out + block(e1 - a1 - fuge, y1 - y0 - fuge, t, s, farben[int(r.integers(len(farben)))], f, ab if r.random() < 0.6 else 0, ohne='-z', fein=fein, bahn=je(voll=0.36, pc=max(0.6, (y1 - y0) * 1.01))).t((a1 + e1) / 2, ym, vor - t / 2 - ym * neig)
    return out


def brocken_(s, seed=1, c=ST, flach=0.75, stoff='stein', ab=9):
    """Kleiner Bruchstein (Halbmaß s) mit vielen Abschlägen, wenige Dreiecke; Mitte im Ursprung."""
    g = rng(seed); m = block(2 * s * g.uniform(0.85, 1.15), 2 * s * flach, 2 * s * g.uniform(0.7, 1.0), seed, c, s * 0.10, je(voll=ab, pc=5, q=0), stoff, rau=0.0, fein=0.3, kerbe=3.4, bahn=2.2 * s, lf=S.art == 'q' and s > 0.5); m = m.kopie()
    if S.art in ('voll', 'pc') or s > 0.3: k = 1 + 0.16 * rauschen(m.P / s, 0.8, seed, 1); m.P = m.P * k[:, None]
    if not nah() or S.art == 'q': m.P[:, [0, 2]] *= 1 - 0.22 * (m.P[:, 1:2] / (s * flach) + 1) / 2
    return m.r(g.uniform(-14, 14), g.uniform(0, 360), g.uniform(-14, 14))
def zier(l, h, d, c=GOLD, stoff=None):
    """Zierleiste nach x (Mitte im Ursprung); im Spiel ein schlichter Stab."""
    return leiste(l, h, d, c) if S.art == 'voll' and l < 4 else block(l, h, d, 3, c, min(h, d) * 0.3, 0, stoff or lack(c)[0], ohne='-z', g=lack(c)[1], rau=0, fein=0.3, bahn=max(h, 0.03) * 1.01)


# ------------------------------------------------------------------ Zeichen und Friese
def _ein(p, tol):
    q = np.vstack([p, p[:1]]); i = int(np.argmax(np.linalg.norm(p - p[0], axis=1))); return np.vstack([duenn(q[:i + 1], tol)[:-1], duenn(q[i:], tol)[:-1]]) if len(p) > 4 else p
def _tol(): return je(voll=0.006, pc=0.020, q=0.045, pcf=0.06, qf=0.08)
def _fl(p): return 0.5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])
def umrisse(name, h, tol=None):
    """Teile eines Zeichens in Metern: [(Außenlinie, Loch)] (gegen den Uhrzeigersinn, Loch umgekehrt)."""
    out = []; tol = _tol() if tol is None else tol
    for p, l in Z.Z[name]:
        p = _ein(p, tol); p = p if _fl(p) > 0 else p[::-1]
        if l is not None: l = _ein(l, tol); l = (l if _fl(l) < 0 else l[::-1]) * h
        out.append((p * h, l))
    return out


def lochplatte(aussen, loecher=(), z=0.0, stoff='stein', c=ST, bahn=None, u0=0.0, g=0.0):
    """Ebene Fläche mit Löchern, Vorderseite +z."""
    aussen = np.asarray(aussen, float); loecher = list(loecher); P = np.vstack([aussen] + loecher); e = np.cumsum([len(aussen)] + [len(l) for l in loecher]).astype(np.uint32); t = earcut.triangulate_float64(np.ascontiguousarray(P, float), e).reshape(-1, 3).astype(int)
    a = kreuz2(P[t[:, 1]] - P[t[:, 0]], P[t[:, 2]] - P[t[:, 0]]); t = t[np.abs(a) > 1e-12]; a = a[np.abs(a) > 1e-12]; t = np.where((a < 0)[:, None], t[:, ::-1], t); b_ = bahn or np.ptp(aussen[:, 1]) * 1.02
    return M(np.c_[P, np.full(len(P), z)], np.tile([0, 0, 1.0], (len(P), 1)), uv(stoff, P[:, 0], P[:, 1] - aussen[:, 1].min(), u0, STREIFEN[stoff][3] / b_), None, np.full(len(P), g), t).f(c)
def _wand(p, z0, z1, c, stoff='stein', innen=True, hell=1.0, g=0.0):
    """Seitenwand entlang eines Umrisses von z0 nach z1. innen: schaut in die Vertiefung."""
    p = p if _fl(p) > 0 else p[::-1]; n = len(p); q = np.roll(p, -1, 0); d = q - p; nn = np.stack([d[:, 1], -d[:, 0]], 1); nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9); nn = -nn if innen else nn
    P = np.concatenate([np.c_[p, np.full(n, z0)], np.c_[q, np.full(n, z0)], np.c_[q, np.full(n, z1)], np.c_[p, np.full(n, z1)]]); N = np.tile(np.c_[nn, np.zeros(n)], (4, 1)); i = np.arange(n); F = np.concatenate([np.stack([i, i + n, i + 2 * n], 1), np.stack([i, i + 2 * n, i + 3 * n], 1)])
    fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); F = np.where(((fn * N[F[:, 0]]).sum(1) < 0)[:, None], F[:, ::-1], F); hh = hell * (1 + 0.30 * np.clip(N[:, 1:2], -1, 1)); return M(P, N, uv(stoff, P[:, 0] + P[:, 1], P[:, 2] * 0 + 0.01), np.repeat(hh, 3, 1), np.full(len(P), g), F).f(c)


def zeichen(name, h, d=0.008, c=GOLD, stoff='metall', g=1.0, f=None, mitte=False):
    """Erhabenes Zeichen, Fuß bei y = 0, Rückseite z = 0. In den leichten Fassungen nur die Vorderseite."""
    out = M(); f = min(d * 0.45, h * 0.012) if f is None else f
    for p, l in umrisse(name, h):
        if l is not None or S.art != 'voll':
            out = out + lochplatte(p, [] if l is None else [l], d, stoff, c, g=g)
            if S.art in ('voll', 'pc'): out = out + _wand(p, 0, d, c, stoff, False, g=g) + (_wand(l, 0, d, c, stoff, True, g=g) if l is not None else M())
        else: out = out + platte(p, d, f, stoff, c, g, unten=False, streu=0.02)
    return out if not mitte else out.t(0, -h / 2, 0)


def inschrift(w, h, seed=1, n=None, c=ST, grund=LAPIS, tief=0.018, rand=0.10, paare=0.35, spalten=False, gold=False, u0=None):
    """Tafel mit echt eingemeißelten Zeichen (Vorderseite z = 0, Mitte im Ursprung). spalten: Zeichen untereinander. Handy und Ferne: gemalter Streifen."""
    if spalten: n = n or max(1, int(round(h / (w * 0.92)))); L = [(q, 0, h / 2 - (i + 0.5) * h / n) for i, q in enumerate(Z.felder(seed, n, paare))]; hz_ = h / n * (1 - 1.4 * rand); bz = w * (1 - 2 * rand)
    else: n = n or max(1, int(round(w / (h * 0.86)))); L = [(q, -w / 2 + (i + 0.5) * w / n, 0) for i, q in enumerate(Z.felder(seed, n, paare))]; hz_ = h * (1 - 2 * rand); bz = w / n * 0.88
    if S.art in ('q', 'pcf', 'qf') and not spalten: return feld4((-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0), 'gold' if gold else 'hiero', '#ffffff' if gold else c, h, 1, streu=0, u0=rng(seed).uniform(0, 1))
    loch, boden, waende, ins = [], M(), M(), M(); gs, gg = ('metall', 1.0) if gold else ('stein', 0.0)
    if not fern():
        for fe, cx, cy in L:
            for nm, x0, y0, gr in fe:
                x1, x2, y1, y2 = Z.BREIT[nm]; gb = min(gr * hz_, bz / (x2 - x1)); o = A(cx - (x1 + x2) / 2 * gb, cy - hz_ / 2 + y0 * hz_ + (gr * hz_ - gb) * 0.5 * (nm not in Z.FLACH)); T = [(p + o, None if l is None else l + o) for p, l in umrisse(nm, gb)]
                if S.art == 'q': boden = boden + sum((lochplatte(p, [] if l is None else [l], 0.002, gs, grund, g=gg) for p, l in T), M()); continue
                for p in _vereint([p for p, _ in T]): loch.append(p[::-1]); boden = boden + lochplatte(p, [], -tief, gs, grund, g=gg); waende = waende + _wand(p, -tief, 0, c, hell=0.80)
                for _, l in T:
                    if l is not None: ins = ins + lochplatte(l[::-1], [], 0, 'stein', c) + _wand(l, -tief, 0, c, innen=False, hell=0.8)
    return lochplatte(recht2d(w, h), loch, 0.0, 'stein', c, bahn=max(h, 0.05) * 1.01, u0=rng(seed).uniform(0, 5) if u0 is None else u0) + boden + waende + ins + (_wand(recht2d(w, h), -tief - 0.012, 0, c, innen=False, hell=0.95) if S.art in ('voll', 'pc') else M())


def _vereint(L):
    """Überlappende Teile eines Zeichens zu einem Umriss vereinen (earcut verträgt keine Überschneidungen)."""
    from shapely.geometry import Polygon, MultiPolygon; from shapely.ops import unary_union
    u = unary_union([Polygon(p).buffer(0) for p in L]); g = list(u.geoms) if isinstance(u, MultiPolygon) else [u]; out = [np.asarray(q.exterior.coords)[:-1] for q in g if q.area > 1e-9]; return [p if _fl(p) > 0 else p[::-1] for p in out]


def fries(l, h, stoff='gold', z=0.0, n=1, c='#ffffff', u0=None):
    """Flaches Zierband (Mitte im Ursprung, Vorderseite +z); Bild ohne Verzerrung."""
    k = STREIFEN[stoff][3] / h; x = np.linspace(-l / 2, l / 2, n + 1); u0 = zuf() if u0 is None else u0; P = np.concatenate([np.c_[x, np.full(n + 1, h / 2), 0 * x + z], np.c_[x, np.full(n + 1, -h / 2), 0 * x + z]]); U = np.concatenate([uv(stoff, x * k, 0 * x, u0, band=True), uv(stoff, x * k, 0 * x + 1, u0, band=True)]); i = np.arange(n); F = np.concatenate([np.stack([i, i + n + 1, i + 1], 1), np.stack([i + 1, i + n + 1, i + n + 2], 1)]); return M(P, np.tile([0, 0, 1.0], (len(P), 1)), U, None, np.full(len(P), 0.35), F).f(c)
def friesring(r, y, h, stoff='gold', n=40, r2=None, c='#ffffff', g=0.35, w0=0, w1=360, wdh=None, v0=0.0, v1=1.0):
    """Zierband um einen runden Körper; r unten, r2 oben, y = Mitte. v0…v1 = Ausschnitt des Streifens von oben nach unten."""
    n = max(3, int(round(n * abs(w1 - w0) / 360))); th = np.radians(np.linspace(w0, w1, n + 1)); r2 = r if r2 is None else r2; k = wdh or max(1, round(abs(np.radians(w1 - w0)) * (r + r2) / 2 * STREIFEN[stoff][3] * (v1 - v0) / h / STREIFEN[stoff][2] * 4)) / 4; P, N, U = [], [], []
    for q, rr, v in ((h / 2, r2, v0), (-h / 2, r, v1)): P.append(np.stack([np.sin(th) * rr, 0 * th + y + q, np.cos(th) * rr], 1)); N.append(np.stack([np.sin(th), 0 * th + (r - r2) / h, np.cos(th)], 1)); U.append(uv(stoff, np.linspace(0, k, n + 1) * STREIFEN[stoff][2], 0 * th + v, 0.0, band=True))
    i = np.arange(n); F = np.concatenate([np.stack([i, i + n + 1, i + 1], 1), np.stack([i + 1, i + n + 1, i + n + 2], 1)]); return M(np.vstack(P), norm(np.vstack(N)), np.vstack(U), None, np.full(2 * n + 2, g), F).f(c)


def _netz(PP, stoff, c, g, hell=None, skal=0.4, aus=None):
    """Gitterfläche (n, m, 3) mit gemittelten Normalen; aus = Richtung, in die die Vorderseite schaut (Vektor oder Punkt→Vektor)."""
    f = bau._gitter(*PP.shape[:2]); P = PP.reshape(-1, 3); N = normalen(P, f); R = aus(P) if callable(aus) else np.asarray(aus if aus is not None else (0, 0, 1), float); s = (N * R).sum()
    if s < 0: f = f[:, ::-1]; N = -N
    lu = np.r_[0, np.cumsum(np.linalg.norm(np.diff(PP, axis=0), axis=-1).mean(1))]; lv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(PP, axis=1), axis=-1).mean(0))]; U, V = np.meshgrid(lu, lv, indexing='ij'); return M(P, N, uv(stoff, U.ravel(), V.ravel(), None, min(skal, STREIFEN[stoff][3] / max(1e-6, lv[-1]))), None if hell is None else np.repeat(np.asarray(hell, float).reshape(-1, 1), 3, 1), np.full(len(P), g), f).f(c)


def hohlkehle(l, h, aus, farben=(LAPIS, CREME_, TUERKIS, CREME_, KARNEOL, CREME_), blatt=0.13, c=ST, rundstab=True, geh=(1, 1), deck=0.22):
    """Ägyptisches Kranzgesims: Rundstab, Hohlkehle mit bemalten Blättern, Deckplatte. Länge l in x, Unterkante y = 0, wölbt sich nach +z.
    geh: Enden auf Gehrung (1) oder gerade (0)."""
    hr = h * 0.16 if rundstab else 0.0; hd = h * deck; hk = h - hr - hd; t = np.linspace(0, 1, je(voll=7, pc=4, q=2, pcf=2, qf=1) + 1); pz = aus * (1 - np.cos(t * np.pi / 2)) ** 0.9; py = hr + hk * np.sin(t * np.pi / 2); e = lambda s, z: s * (l / 2 + (z if geh[0 if s < 0 else 1] else 0 * z)); out = M()
    if S.art in ('q', 'pcf', 'qf'):
        k = STREIFEN['borte'][3] / hk; P = [np.stack([e(s, pz), py, pz], 1) for s in (-1, 1)]; U = [uv('borte', e(s, pz) * k, 1 - t, 0.0, band=True) for s in (-1, 1)]; N = norm(np.stack([0 * t, -np.gradient(pz), np.gradient(py)], 1)); n = len(t); i = np.arange(n - 1); F = np.concatenate([np.stack([i, i + n, i + n + 1], 1), np.stack([i, i + n + 1, i + 1], 1)]); out = M(np.vstack(P), np.vstack([N, N]), np.vstack(U), None, None, F)
    else:
        n = max(2, int(round(l / blatt))); tr = lambda x, z: x * (1 + z / (l / 2) * (geh[0] if x < 0 else geh[1])); q = 3 if S.art == 'voll' else 1; w = np.linspace(0, 1, q + 1); wo = (0.010 if S.art == 'voll' else 0.0) * np.sin(np.pi * w)
        for j in range(n): x0, x1 = -l / 2 + j * l / n, -l / 2 + (j + 1) * l / n; X = x0 + (x1 - x0) * (0.04 + 0.92 * w); out = out + _netz(np.array([[(tr(x, z), y - a * 0.4, z + a) for x, a in zip(X, wo)] for y, z in zip(py, pz)]), 'email', farben[j % len(farben)], 0.3, np.repeat(0.80 + 0.30 * t[:, None], q + 1, 1))
        if S.art == 'voll': out = out + _netz(np.array([[(e(s, z), y, z - 0.012) for s in (-1, 1)] for y, z in zip(py, pz)]), 'stein', TIEF, 0)
    if rundstab: out = out + rohr([(-(l / 2 + hr * 0.5 * geh[0]), hr / 2, hr * 0.12), (l / 2 + hr * 0.5 * geh[1], hr / 2, hr * 0.12)], hr * 0.5, seg(10, 6, 4), 'stein', c, zu=False)
    x0, x1 = e(-1, aus), e(1, aus); return out + feld4((x0, h - hd, aus), (x1, h - hd, aus), (x1, h, aus), (x0, h, aus), 'stein', HELLS, bahn=max(hd * 1.01, 0.2))


def kranz(sx, sz, h, aus, deckel=True, **k):
    """Kranzgesims um einen rechteckigen Körper (Unterkante y = 0), oben geschlossen."""
    out = hohlkehle(sx, h, aus, **k).t(0, 0, sz / 2) + hohlkehle(sx, h, aus, **k).t(0, 0, sz / 2).r(0, 180, 0) + hohlkehle(sz, h, aus, **k).t(0, 0, sx / 2).r(0, 90, 0) + hohlkehle(sz, h, aus, **k).t(0, 0, sx / 2).r(0, -90, 0); X, Y = sx / 2 + aus, sz / 2 + aus
    return out + (feld4((-X, h, Y), (X, h, Y), (X, h, -Y), (-X, h, -Y), 'stein', HELLS) if deckel else M())


# ------------------------------------------------------------------ Säulen
def saeule(h, r, seed=1, art='papyrus', n=None, stiele=8, c=ST, sockel_=True, deck=True, bund=(LAPIS, GOLD, TUERKIS, GOLD, KARNEOL), abb=None):
    """Bündelsäule: Trommelfuß, geschwellter Schaft aus Papyrusstielen, bunte Schnürung, Kelchkapitell mit Blättern, Deckplatte. abb = Höhe, in der sie abgebrochen ist."""
    out = M(); hs = h * 0.055 if sockel_ else 0; hk = h * 0.20; hd = h * 0.055 if deck else 0; y0, y1 = hs, h - hk - hd; g_ = n or 48; na = seg(g_, 16, 8, 6, 5); rs = lambda y: r * np.interp((y - y0) / (y1 - y0), [0, 0.06, 0.18, 0.7, 1], [0.86, 0.98, 1.0, 0.92, 0.80])
    if sockel_: out = out + ohne_unten(dreh([(0, 0), (r * 1.30, 0), (r * 1.34, hs * 0.18), (r * 1.34, hs * 0.72), (r * 1.26, hs), (0, hs)] if S.art == 'voll' else [(0, 0), (r * 1.34, 0), (r * 1.34, hs), (0, hs)], na, 'stein', HELLS, laengs=False))
    mo = (lambda th, y: 1 + 0.050 * np.abs(np.cos(th * stiele / 2)) ** 0.7 - 0.02) if S.art in ('voll', 'pc') else None; ye = y1 if abb is None else abb
    P = [(rs(y), y) for y in np.linspace(y0, ye, je(voll=26, pc=5, q=3, pcf=2, qf=2))]; sch = dreh(P, seg(max(g_, stiele * 8), stiele * 3, 9, 6, 5), 'stein', c, mod=mo, laengs=True, hohl=False, skal=je(voll=1.0, pc=0.5, q=0.25)); sch.C = sch.C * (0.80 + 0.20 * np.clip((sch.P[:, 1:2] - y0) / (h * 0.12), 0, 1)); out = out + sch
    if S.art in ('voll', 'pc') or S.misch:   # Hüllblätter am Fuß
        z = je(voll=16, pc=8, q=8); hb = h * 0.10; b = TAU * r / z * 1.05
        for i in range(z): f = [TUERKIS, LAPIS][i % 2]; q = platte(np.array([(-b / 2, 0), (b / 2, 0), (b * 0.36, hb * 0.55), (0, hb), (-b * 0.36, hb * 0.55)]), 0.014, 0.004, 'email', f, 0.3, unten=False) if S.art == 'voll' else lochplatte(np.array([(-b / 2, 0), (b / 2, 0), (0, hb)]), [], 0.012, 'email', f, g=0.3); out = out + q.r(3.0, 0, 0).t(0, y0 + 0.004, r * (0.90 if S.art == 'voll' else 0.875)).r(0, (i + 0.5) * 360 / z, 0)
    yf = y0 + (y1 - y0) * 0.60
    if nah() and (abb is None or abb > yf + h * 0.05): out = out + friesring(rs(yf) * (1.06 if mo else 1.03), yf, h * 0.075, 'gold', int(je(voll=48, pc=16, q=8)))
    if abb is not None: return out
    hb = h * 0.018; yb = y1 - 5 * hb * 1.05; q = r * 0.86
    if fern(): out = out + dreh([(q, yb), (q, y1)], na, 'weiss', LAPIS, laengs=False)
    else:
        for i in range(5): y = yb + i * hb * 1.05; st, gl = lack(bund[i]); out = out + dreh([(q, y), (q + hb * 0.5, y + hb * 0.25), (q + hb * 0.5, y + hb * 0.75), (q, y + hb)] if S.art != 'q' else [(q + hb * 0.4, y), (q + hb * 0.4, y + hb)], na, st, bund[i], gl, laengs=False, hart=60)
    out = out + kapitell(r, hk, art).t(0, y1, 0)
    if deck: out = out + block(r * 2.0, hd, r * 2.0, seed + 3, HELLS, 0.02, 2).t(0, h - hd / 2, 0)
    return out


def kapitell(r, h, art='papyrus'):
    """Kelch aus zwei Kränzen bemalter Blätter; art papyrus (offene Dolde), lotus (Knospe), palme (Wedel)."""
    ro = {'papyrus': 1.42, 'lotus': 1.22, 'palme': 1.36}[art] * r; n = seg(40, 14, 8, 6, 5); prof = spline([(r * 0.82, 0), (r * 0.90, h * 0.25), (r * 1.02, h * 0.55), (ro * 0.93, h * 0.86), (ro, h * 0.96), (ro * 0.96, h), (0, h)], je(voll=4, pc=2, q=1), (4, 5)) if not fern() else np.array([(r * 0.82, 0), (r * 1.0, h * 0.5), (ro, h), (0, h)], float)
    if S.art in ('q', 'pcf', 'qf'):
        m = dreh(prof[-2:], n, 'stein', HELLS, laengs=False); w_ = max(1, round(TAU * r / h * STREIFEN['borte'][3] / STREIFEN['borte'][2] * 2)) / 2
        for (r0, y0), (r1, y1) in zip(prof[:-2], prof[1:-1]):
            if y1 - y0 > 1e-6: m = m + friesring(r0, (y0 + y1) / 2, y1 - y0, 'borte', int(round(n * S.q)), r1, wdh=w_, v0=1 - y1 / h, v1=1 - y0 / h)
        return m
    m = dreh(prof, n, 'stein', HELLS, laengs=False); z = {'papyrus': 16, 'lotus': 12, 'palme': 9}[art]; rp = lambda y: float(np.interp(y, prof[:, 1], np.maximum(prof[:, 0], 0.2 * r)))
    for k, (z_, y1, br, farb, vor) in enumerate(((z, 0.97, 0.98, [TUERKIS, LAPIS], 0.010), (z // 2, 0.70, 1.1, [GOLD, KARNEOL], 0.022), (z // 2, 0.45, 0.9, [CREME_, CREME_], 0.032))):
        T = np.linspace(0, y1, je(voll=8, pc=4))
        for i in range(z_):
            L = []; fa = farb[i % len(farb)]; st, gl = lack(fa)
            for t in T: e = t / y1; b = br * TAU * rp(t * h) / z_ * (0.42 * (1 - e ** 3.0) * (0.75 + 0.5 * e) if art != 'lotus' else 0.42 * (1 - e ** 1.8)); L.append((b, t * h, rp(t * h) + vor * r * (1 + 0.6 * e)))
            m = m + _netz(np.array([[(s * b, y, R * np.cos(b * s / R) + (0.012 * r if s == 0 else 0)) for s in (-1, 0, 1)] for b, y, R in L]), st, fa, gl, np.repeat(np.linspace(0.72, 1.15, len(T))[:, None], 3, 1)).r(0, np.degrees((i + 0.5 * (k % 2)) * TAU / z_), 0)
    return m + dreh([(ro * 1.0, h * 0.935), (ro * 1.03, h * 0.955), (ro * 1.0, h * 0.975)], n, 'metall', GOLD, 1.0, laengs=False, hart=60)


# ------------------------------------------------------------------ Relieffiguren im Profil (schauen nach +x)
def figur(kopf='falke', h=1.0, d=0.03, krone='sonne', stab=True, rock=GOLD, haut='#c8824e', haar=LAPIS, gabe='ankh', stoff_='stein'):
    """Schreitende Gestalt als geschichtetes Relief: Beine, Schurz, Rumpf, Kragen, Arme, Kopf, Krone, Stab."""
    P = lambda *q: np.array(q, float); w = lambda p, n=3: Z.weich(p, n); F_ = '#2c2f52'
    L = [(w([(-.12, .50), (.01, .50), (-.02, .28), (-.12, .06), (-.03, .035), (-.02, .0), (-.23, .0), (-.21, .06), (-.13, .28)]), haut, 0), (w([(.0, .50), (.13, .50), (.17, .28), (.155, .06), (.27, .035), (.28, .0), (.08, .0), (.085, .06), (.06, .28)]), haut, 1), (w([(-.10, .56), (.10, .56), (.17, .44), (.22, .31), (.02, .33), (-.13, .33), (-.13, .44)]), rock, 2), (P((.02, .54), (.09, .54), (.20, .31), (.10, .30)), TUERKIS, 3), (P((-.105, .545), (.105, .545), (.10, .580), (-.10, .580)), KARNEOL, 3),
         (w([(-.09, .57), (.09, .57), (.13, .70), (.18, .80), (.08, .85), (-.08, .85), (-.18, .80), (-.13, .70)]), haut, 1), (Z.strich([(-.16, .80), (-.215, .66), (-.17, .50)], [.075, .060, .045], 3), haut, 2), (Z.strich([(.16, .80), (.24, .665), (.37, .735)], [.075, .060, .045], 3), haut, 2), (w([(-.15, .82), (0, .755), (.15, .82), (.07, .865), (-.07, .865)]), TUERKIS, 3), (w([(-.11, .835), (0, .79), (.11, .835), (.05, .87), (-.05, .87)]), GOLD, 4)]
    K = {'falke': [([(-.07, .86), (-.085, .96), (-.05, 1.05), (.03, 1.065), (.085, 1.02), (.125, .965), (.075, .95), (.06, .86)], '#8a5a34'), ([(-.09, .86), (-.10, .97), (-.055, 1.055), (.0, 1.05), (-.02, .95), (-.015, .84)], haar)],
         'schakal': [([(-.07, .86), (-.07, .97), (-.04, 1.03), (.03, 1.03), (.09, .985), (.185, .955), (.18, .925), (.08, .92), (.06, .86)], F_), ([(-.055, 1.02), (-.045, 1.15), (.0, 1.03)], F_), ([(.0, 1.02), (.025, 1.14), (.04, 1.01)], F_), ([(-.09, .86), (-.095, .96), (-.055, 1.03), (-.01, 1.0), (-.02, .85)], haar)],
         'ibis': [([(-.06, .86), (-.065, .97), (-.03, 1.03), (.04, 1.03), (.10, .985), (.17, .90), (.185, .84), (.14, .905), (.07, .95), (.05, .86)], '#e8e0d0'), ([(-.09, .86), (-.095, .97), (-.045, 1.04), (.0, 1.02), (-.015, .85)], haar)],
         'mensch': [([(-.05, .86), (-.06, .97), (-.02, 1.05), (.05, 1.045), (.085, .99), (.10, .965), (.08, .93), (.07, .905), (.04, .895), (.04, .86)], haut), ([(-.11, .83), (-.115, .97), (-.05, 1.075), (.045, 1.07), (.05, 1.02), (.0, .985), (-.01, .84)], haar)],
         'katze': [([(-.06, .86), (-.07, .97), (-.04, 1.02), (.03, 1.03), (.09, .98), (.10, .945), (.05, .92), (.04, .86)], '#d0a060'), ([(-.045, 1.01), (-.04, 1.10), (.02, 1.02)], '#d0a060'), ([(-.09, .86), (-.095, .96), (-.05, 1.03), (-.01, .99), (-.02, .85)], haar)]}[kopf]
    L += [(w(p), c, 4 + (c == haar)) for p, c in K]; ky = 1.045
    if krone == 'sonne': L += [(Z.oval(.0, ky + .11, .095, n=20), KARNEOL, 5), (w([(-.13, ky + .16), (-.09, ky + .02), (0, ky - .015), (.09, ky + .02), (.13, ky + .16), (.055, ky + .02), (0, ky + .005), (-.055, ky + .02)]), GOLD, 6)]
    elif krone == 'federn': L += [(w([(s * .005, ky), (s * .06, ky + .10), (s * .05, ky + .27), (s * .015, ky + .24)]), c, 5) for s, c in ((-1, TUERKIS), (1, LAPIS))]
    elif krone == 'weiss': L += [(w([(-.07, ky - .02), (-.075, ky + .10), (-.02, ky + .24), (.02, ky + .24), (.035, ky + .10), (.055, ky + .0)]), CREME_, 5)]
    if stab: L += [(np.array([(.372, 0), (.398, 0), (.396, .94), (.43, .965), (.455, 1.04), (.43, 1.08), (.40, 1.03), (.372, 1.03), (.34, 1.10), (.325, 1.04), (.355, .965), (.374, .94)]), GOLD, 5)]
    if gabe: L += [(p * .20 + [-.165, .33], GOLD, 4) for p, l in Z.Z[gabe]]
    if S.art in ('voll', 'pc'): L += [(Z.oval(.035 if kopf != 'schakal' else .045, .985, .014, .008, 8), CREME_, 7)]
    out = M(); tol = je(voll=0.004, pc=0.012, q=0.03, pcf=0.05, qf=0.06); lage = d * 0.16
    for p, c, k in L:
        p = _ein(np.asarray(p, float), tol) * h
        if len(p) < 3: continue
        st, gg = ('metall', 1.0) if edel(c) else (stoff_, 0.15); z = d * 0.45 + k * lage
        if S.art == 'voll': out = out + platte(p, z, min(0.010 * h, d * 0.30), st, c, gg, unten=False, streu=0.03)
        else: p = p if _fl(p) > 0 else p[::-1]; out = out + lochplatte(p, [], z, st, c, g=gg) + (_wand(p, 0, z, c, st, False) if S.art == 'pc' and k < 3 else M())
    return out


# ------------------------------------------------------------------ Flügelsonne, Skarabäus, Uräus
def feder(l, b, d=0.006, c=LAPIS, spitze=GOLD):
    """Schmuckfeder nach +x: Fahne in Email, goldener Kiel, farbige Spitze; am Ursprung angesetzt."""
    e = lambda x: b / 2 * np.clip(x * 9, 0.35, 1) * np.sqrt(np.maximum(0, 1 - np.clip((x - 0.80) / 0.20, 0, 1) ** 2)); n = je(voll=9, pc=4, q=2); x = np.r_[0, 0.4, np.linspace(0.8, 1, n)] if S.art == 'voll' else np.r_[0, np.linspace(0.8, 1, n)]
    def um(x, k): U = np.vstack([np.c_[x * l, -e(x) * k], np.c_[x * l, e(x) * k][::-1]]); return U[np.r_[True, np.linalg.norm(np.diff(U, axis=0), axis=1) > 1e-6]]
    if S.art != 'voll':
        m = lochplatte(um(x, 1), [], d, 'email', c, g=0.3)
        if S.misch: m = m + (lochplatte(um(np.array([0.86, 0.94, 1.0]), 0.92), [], d * 1.10, lack(spitze)[0], spitze, g=0.6) if spitze else M()) + lochplatte(np.array([(0, -b * 0.07), (l * 0.84, -b * 0.035), (l * 0.84, b * 0.035), (0, b * 0.07)]), [], d * 1.16, 'metall', GOLD, g=1.0)   # feinere Quest-Fassung: goldener Kiel, farbige Spitze
        return m
    st, gg = lack(spitze); return platte(um(x, 1), d, d * 0.35, 'email', c, 0.3, unten=False, streu=0.05) + platte(um(np.linspace(0.62, 1, 9), 0.82), d * 1.18, 0, st, spitze, 0.6, unten=False) + quader(l * 0.88, b * 0.10, d * 0.6, 'metall', 0, 0, GOLD, g=1.0, tl=9).t(l * 0.44, 0, d * 1.15)


def fluegel(l, h, d=0.03, reihen=3, n=11, farben=(LAPIS, TUERKIS, KARNEOL), heb=8, senk=52):
    """Ausgebreiteter Schmuckflügel nach +x (Ansatz im Ursprung): Schwungfedern gefächert, darüber kürzere Decken, goldener Bug."""
    out = M(); fq = S.misch > 0 and S.art == 'q'; nn = je(voll=n, pc=max(5, int(n * 0.6)), q=5, pcf=4, qf=3) if not fq else max(6, int(n * 0.7)); st = 0.06 if fq else 0.012   # feinere Quest-Fassung: mehr Federn, klar geschichtet (sonst flimmern Kiel und Spitze)
    for r in range(reihen if S.art in ('voll', 'pc') or S.misch else 2 if nah() else 1):
        L = l * (1.0, 0.66, 0.40)[r]; k = max(3, int(round(nn * (1.0, 0.9, 0.7)[r])))
        for i in range(k): t = i / (k - 1); w = heb - (heb + senk) * t ** 1.05; x0 = L * 0.34 * (1 - t) ** 1.2; out = out + feder(L * (1 - 0.52 * t) - x0 * 0.6, h * (0.26, 0.24, 0.22)[r] * (11 / max(k, 5)) ** 0.75, d * 0.3, farben[r % len(farben)], (None if r == 0 and fq else GOLD) if r != 1 else KARNEOL).r(0, 0, w).t(x0, -h * 0.04 * t, (st * nn + 0.12 if fq else 0.22) * d * r + i * d * st)
    return out + rohr(spline([(0, h * 0.02, d * 0.75), (l * 0.30, h * 0.16, d * 0.75), (l * 0.62, h * 0.20, d * 0.6), (l * 0.98, h * 0.13, d * 0.4)], je(voll=6, pc=3, q=1)) + A(0, 0, d * st * nn * 2 if fq else 0), lambda t: h * (0.055 - 0.035 * t), seg(8, 5, 3), 'metall', GOLD, 1.0, zu=nah())


def uraeus(h=0.3, c=GOLD):
    """Aufgerichtete Kobra mit Schild, Fuß im Ursprung, schaut nach +z."""
    p = spline([(0, 0, -h * 0.10), (0, h * 0.10, h * 0.10), (0, h * 0.34, h * 0.02), (0, h * 0.66, h * 0.04), (0, h * 0.88, h * 0.08), (0, h * 0.92, h * 0.24)], je(voll=6, pc=3, q=1)); m = rohr(p, lambda t: h * np.interp(t, [0, 0.3, 0.55, 0.75, 0.88, 1], [0.06, 0.07, 0.10, 0.075, 0.085, 0.03]), seg(12, 6, 4), 'metall', c, 1.0)
    m = m.kopie(); m.P[:, 0] *= np.interp(m.P[:, 1] / h, [0.12, 0.35, 0.58, 0.78, 0.9], [1, 1.7, 2.6, 1.5, 1]); m.N = normalen(m.P, m.F, None)
    return m + (lochplatte(np.array([(-.085, .40), (.085, .40), (.13, .60), (.07, .76), (-.07, .76), (-.13, .60)]) * h, [], 0, 'email', LAPIS, g=0.3).t(0, 0, h * 0.145) + quader(h * 0.10, h * 0.30, 0.006, 'email', 0, 1, KARNEOL, tl=9).t(0, h * 0.58, h * 0.148) if S.art in ('voll', 'pc') else M())


def fluegelsonne(b, h, d=0.05, scheibe='sonne', schlangen=True, n=11):
    """Geflügelte Sonnenscheibe, Breite b, Höhe h, Mitte im Ursprung, Vorderseite +z. Ergibt (Fassung, Scheibe, Flügel links, Flügel rechts)."""
    r = h * 0.36; f = fluegel(b / 2 - r * 0.7, h, d, n=n).t(r * 0.72, 0, 0); s = dreh(spline([(0, d * 1.5), (r * 0.6, d * 1.25), (r * 0.94, d * 0.4), (r * 0.94, 0)], je(voll=5, pc=2, q=1)), seg(36, 14, 8), 'weiss', '#ffb448', hart=120).r(90, 0, 0).stoff(scheibe)
    fe = dreh([(r * 0.93, 0), (r * 1.10, 0), (r * 1.10, d * 0.8), (r * 1.02, d * 1.05), (r * 0.93, d * 0.8)], seg(40, 14, 8), 'metall', GOLD, 1.0, hart=30).r(90, 0, 0)
    if schlangen and nah(): fe = fe + sum((uraeus(h * 0.72).r(0, 0, -s_ * 12).t(s_ * r * 1.18, -h * 0.40, d * 0.4) for s_ in (-1, 1)), M())
    return fe, s, f.sx(), f


def skarabaeus(l=0.3, c=LAPIS, gold_=GOLD, beine=True):
    """Schmuckkäfer, liegt in der xy-Ebene, Kopf nach +y, Rücken +z, Länge l, Mitte im Ursprung."""
    n = seg(26, 12, 7); st, gl = lack(c); m = kugel(1.0, n, st, c, gl).s_(l * 0.33, l * 0.38, l * 0.20).t(0, -l * 0.10, 0) + kugel(1.0, n, st, c, gl).s_(l * 0.29, l * 0.15, l * 0.16).t(0, l * 0.29, 0) + kugel(1.0, seg(16, 8, 6), 'metall', gold_, 1.0).s_(l * 0.16, l * 0.10, l * 0.10).t(0, l * 0.44, 0); k = (m.P[m.F][:, :, 2] > -0.02 * l).any(1); m.F = m.F[k]; m.K = m.K[k]; w = lambda x: np.sqrt(max(0, 1 - (x / 0.33) ** 2))
    if nah(): m = m + rohr([(0, l * 0.24, l * 0.156), (0, l * 0.0, l * 0.208), (0, -l * 0.28, l * 0.185), (0, -l * 0.47, l * 0.05)], l * 0.012, seg(6, 4, 3), 'metall', gold_, 1.0) + rohr([(-l * 0.31, l * 0.17, l * 0.02), (-l * 0.18, l * 0.185, l * 0.13), (0, l * 0.19, l * 0.165), (l * 0.18, l * 0.185, l * 0.13), (l * 0.31, l * 0.17, l * 0.02)], l * 0.014, seg(6, 4, 3), 'metall', gold_, 1.0)
    if S.art == 'voll': m = m + sum((rohr([(s * l * x, l * 0.15, l * 0.19 * w(x)), (s * l * x, -l * 0.12, l * 0.203 * w(x)), (s * l * x * 0.7, -l * 0.38, l * 0.12 * w(x))], l * 0.006, 5, 'metall', gold_, 1.0) for s in (-1, 1) for x in (0.10, 0.19, 0.265)), M())
    if beine and nah(): m = m + sum((rohr([(s * l * 0.24, l * y, l * 0.03), (s * l * 0.42, l * (y + dy * 0.6), l * 0.08), (s * l * 0.50, l * (y + dy * 1.5), l * 0.01)], lambda t: l * (0.034 - 0.018 * t), seg(7, 4, 3), 'metall', gold_, 1.0) for s in (-1, 1) for y, dy in ((0.30, 0.22), (-0.02, 0.02), (-0.25, -0.20))), M())
    return m


# ------------------------------------------------------------------ Bildwerke aus Abstandsfeldern
def gruppe(k=0.05): return WE.Gruppe('stein', 'glatt', k=k)
def bildwerk(g, lo, hi, vox, tri, stoff='stein', skal=0.8, hoehe=None, malen=None, patina=0.30, seed=1, kein_unten=True, email=()):
    """Körper der Formen in g (wesen.Gruppe) mit deren Farben. tri = (voll, pc, q, pcf, qf). hoehe(P): zusätzliche Tiefe der Oberfläche, malen(P, N, C, G) → (C, G)."""
    import sdf, fast_simplification as fs; g.fertig(); ziel = dict(zip(('voll', 'pc', 'q', 'pcf', 'qf', 'pcm', 'qm'), list(tri) + [tri[2], tri[2]]))[S.art]; ziel = int(ziel * (tri[1] / ziel) ** S.misch) if S.misch and S.art == 'q' else ziel; v = vox * je(voll=1, pc=1.7, q=2.3, pcf=2.8, qf=3.2); f = g.f if hoehe is None else (lambda P: g.f(P) - hoehe(P))
    V, F = sdf.polygonize(f, A(*lo), A(*hi), v, workers=1)
    if len(F) > ziel: V, F = fs.simplify(V.astype(np.float32), F.astype(np.int32), target_reduction=1 - ziel / len(F), agg=je(voll=3, pc=4, q=5)); V = V.astype(float); F = F.astype(int)
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    if np.einsum('ij,ij->i', V[F[:, 0]], np.cross(V[F[:, 1]], V[F[:, 2]])).sum() < 0: F = F[:, ::-1]; fn = -fn
    if kein_unten: F = F[~((V[F][:, :, 1] < lo[1] + v * 2.5).all(1) & (fn[:, 1] < -0.8 * np.linalg.norm(fn, axis=1)))]
    N = normalen(V, F); D = g.einfluss(V[F].mean(1))[:, g.add]; kl = D.argmin(1); farb = np.array(g.farbe)[g.add]; _, fk = np.unique(np.round(farb, 4), axis=0, return_inverse=True); fk = fk.reshape(-1); kf = fk[kl]; out = M(); GO = [lin(x) for x in (GOLD, GOLD2)]; EM = [lin(x) for x in email]
    for q in np.unique(kf):
        i, inv = np.unique(F[kf == q], return_inverse=True); col = farb[fk == q][0]; go = any(np.allclose(col, x, atol=2e-3) for x in GO); em = any(np.allclose(col, x, atol=2e-3) for x in EM); m = wuerfeluv(V[i], N[i], inv.reshape(-1, 3), 'metall' if go else 'email' if em else stoff, je(voll=1, pc=0.5, q=0.25) * skal * (0.3 if go or em else 1), 1.0 if go else 0.35 if em else 0.0); m.C = np.repeat(col[None], len(m.P), 0); out = out + m
    n = rauschen(out.P, 2.4, seed, 3); u = np.clip(out.N[:, 1], -1, 1); out.C = out.C * (1 + 0.10 * n + 0.10 * u)[:, None]
    if malen: out.C, out.G = malen(out.P, out.N, out.C.copy(), out.G.copy())
    if patina: w = (np.clip(u * 1.4 - 0.5 + 0.5 * n, 0, 1) * patina * (out.G < 0.5))[:, None]; out.C = out.C * (1 - w) + lin(SANDF) * w
    out.C = np.clip(out.C, 0, 1); return out


# ------------------------------------------------------------------ Pharaonenkopf mit Nemes-Tuch
def pharao(h=1.0, haut=GOLD, tuch=(GOLD, LAPIS), bart=True, kragen=True, schlange=True, streifen=9, tri=(9000, 700, 160, 70, 40), vox=0.012):
    """Kopf mit gestreiftem Kopftuch, Höhe h vom Halsansatz (y = 0) bis zum Scheitel, schaut nach +z."""
    g = gruppe(0.06); g.ei('k', (0, .60, .06), (.215, .27, .23), haut); g.ei('k', (0, .46, .10), (.165, .16, .17), haut); g.ei('k', (0, .385, .19), (.065, .05, .06), haut, k=.05); g.kette('k', [(0, .62, .275, .022), (0, .535, .325, .034)], haut, k=.03); g.ei('k', (0, .515, .325), (.045, .022, .03), haut, k=.025)
    for q in (-1, 1): g.ei('k', (q * .085, .625, .265), (.052, .030, .030), haut, k=.02); g.kette('k', [(q * .03, .685, .285, .013), (q * .10, .695, .262, .014), (q * .165, .67, .20, .010)], haut, k=.02); g.ei('k', (q * .115, .525, .20), (.07, .06, .06), haut, k=.05); g.ei('k', (q * .225, .60, .04), (.03, .065, .045), haut, k=.02)
    g.ei('k', (0, .448, .285), (.062, .016, .022), haut, k=.018); g.ei('k', (0, .425, .278), (.050, .017, .022), haut, k=.018); g.kette('k', [(0, .40, .04, .13), (0, .20, .0, .15)], haut, k=.05)
    def malen(P, N, C, G):
        q = np.where(P[:, 0] < 0, -1, 1); au = ((P[:, 0] - q * .085) / .055) ** 2 + ((P[:, 1] - .622) / .024) ** 2; v = P[:, 2] > .18; w = (au < 1) & v; p = np.hypot(P[:, 0] - q * .082, P[:, 1] - .622) < .021; X = np.abs(P[:, 0]); li = ((au >= 1) & (au < 1.9) | (np.abs(P[:, 1] - .622) < .008) & (X > .12) & (X < .19)) & v; C[li] = lin(NACHTS); C[w] = lin('#fff6e6'); C[w & p] = lin('#1a1c30'); G[w | li] = 0.2; return C, G
    m = bildwerk(g, (-.30, .14, -.25), (.30, .90, .42), vox, tri, malen=malen if S.art in ('voll', 'pc') else None, patina=0, skal=0.6)
    ny = je(voll=streifen * 2, pc=streifen, q=5, pcf=3, qf=2); nw = je(voll=36, pc=14, q=8, pcf=6, qf=5); T = np.linspace(0, 1, ny + 1); W = np.linspace(-1, 1, nw + 1)
    def ring_(t, w):   # t 0 = Scheitel, 1 = Schulter; w −1…1 um den Hinterkopf herum, ±1 = Rand am Gesicht
        y = .94 - .79 * t; b = np.interp(t, [0, .04, .10, .30, .55, .80, 1], [.0, .16, .235, .295, .345, .395, .41]); dz = np.interp(t, [0, .04, .10, .30, .60, 1], [.0, .16, .235, .29, .27, .22]); a = w * np.radians(np.interp(t, [0, .16, .24, .45, 1], [180, 180, 112, 108, 122])); return np.stack([np.sin(a) * b, y + 0 * w, -np.cos(a) * dz + .03 * np.abs(w) ** 4], -1)
    for i in range(ny):   # Tuch: waagerechte Streifen, jede Reihe mit eigenen Ecken (scharfe Farbgrenzen)
        q = 3 if S.art == 'voll' else 1; k = np.linspace(0, 1, q + 1); P = np.stack([ring_(t, W) for t in T[i] + (T[i + 1] - T[i]) * k]); d = P - [0, .5, 0]; P = P + norm(d) * (np.sin(np.pi * k) * 0.010 * (q > 1))[:, None, None]; c = tuch[i % 2]; st, gg = lack(c); mm = _netz(P, st, c, gg, aus=lambda p: p - [0, .5, 0]); m = m + mm
        if voll(): m = m + M(mm.P - mm.N * 0.018, -mm.N, mm.U, mm.C * 0.6, mm.G, mm.F[:, ::-1])
    if S.art == 'voll': m = m + sum((rohr([ring_(t, np.array([s]))[0] for t in np.linspace(.2, 1, 14)], .012, 6, 'metall', GOLD, 1.0) for s in (-1.0, 1.0)), M())
    a = np.radians(np.linspace(-112, 112, je(voll=25, pc=9, q=5))); m = m + rohr(np.stack([np.sin(a) * .245, .775 - .03 * np.cos(a), np.cos(a) * .255 + .045], 1), .020, seg(7, 4, 3), 'metall', GOLD, 1.0)   # Stirnband
    k = je(voll=9, pc=5, q=2, pcf=1, qf=1); xi, xa, zv = lambda y: .225 + .10 * (.40 - y), lambda y: .345 + .05 * (.40 - y), lambda y: .15 + .12 * np.clip(.40 - y, 0, .3)
    for i in range(k):   # Lappen vor den Schultern
        y1, y0 = .40 - .44 * i / k, .40 - .44 * (i + 1) / k; c = tuch[i % 2]; st, gg = lack(c); p = [(xi(y0), y0, zv(y0) + .02), (xa(y0), y0, zv(y0) - .07), (xa(y1), y1, zv(y1) - .07), (xi(y1), y1, zv(y1) + .02)]; q = feld4(*p, st, c, 0.3, 1, gg, streu=0)
        if voll(): b = q.kopie(); b.P = b.P - b.N * .04; b.F = b.F[:, ::-1]; b.N = -b.N; q = q + b
        if S.art == 'voll': q = q + rohr([p[0], p[1]], .010, 6, 'metall', GOLD, 1.0)
        m = m + q + q.sx()
    if bart: bc = LAPIS if edel(haut) else NACHTS; m = m + dreh(spline([(0, .13), (.040, .135), (.044, .20), (.034, .375), (0, .385)], je(voll=3, pc=1, q=1)), seg(12, 6, 4), 'email', bc, 0.4, mod=(lambda t, y: 1 + .07 * np.sin(y * 150)) if S.art == 'voll' else None).r(-6, 0, 0).t(0, 0, .245)
    if schlange: m = m + uraeus(.23).t(0, .745, .275)
    if kragen and nah(): m = m + halskragen(.19, .44, 0.17).t(0, .06, 0)
    return m.s_(h)
pharao_offen = pharao
def pharao(h=1.0, haut=GOLD, tuch=(GOLD, LAPIS), **k):
    """Kopf mit geschlossenem Scheitel (das Tuch allein lässt über der Stirn einen Spalt); in den leichten Fassungen liegt unter dem Tuch eine geschlossene Form."""
    m = pharao_offen(h, haut, tuch, **k)
    if S.art in ('voll', 'pc'): st, gg = lack(tuch[0]); return m + dreh([(.108, .918), (.075, .938), (0, .946)], seg(20, 8, 5), st, tuch[0], gg, laengs=False).t(0, 0, .02).s_(h)
    return m + dreh([(.30, .14), (.29, .48), (.24, .78), (0, .93)], 7 / max(S.q, 1e-6), 'email', tuch[1], .3, laengs=False).s_(1.12, 1, .80).t(0, 0, -.05).s_(h)

def halskragen(ri, ra, fall=0.15, farben=(GOLD, LAPIS, TUERKIS, KARNEOL, LAPIS, GOLD), w0=-115, w1=115):
    """Breiter Perlenkragen (Usech): Ringe in wechselnden Farben, vorn gewölbt; Hals im Ursprung."""
    out = M(); n = je(voll=30, pc=12, q=6); farben = farben if S.art != 'q' else farben[::2]; k = len(farben); w = np.radians(np.linspace(w0, w1, n + 1)); fl = lambda r: -fall * np.clip((r - ri) / (ra - ri), 0, 2) ** 1.5; q = 3 if S.art == 'voll' else 1
    for i, c in enumerate(farben):
        r0, r1 = ri + (ra - ri) * i / k, ri + (ra - ri) * (i + 1) / k; t = np.linspace(0, 1, q + 1); st, gg = lack(c); hell = np.ones((q + 1, n + 1)) * (1 if edel(c) or S.art != 'voll' else 0.86 + 0.24 * (np.arange(n + 1) % 2)); out = out + _netz(np.stack([np.stack([np.sin(w) * r, 0 * w + fl(r) + np.sin(np.pi * s) * 0.012 * (q > 1), np.cos(w) * r * 0.80], -1) for r, s in zip(r0 + (r1 - r0) * t, t)]), st, c, gg, hell, aus=(0, 1, 0.01))
    if S.art == 'voll': out = out + sum((dreh([(0, -.035), (.012, -.02), (.008, 0), (0, .004)], 8, 'email', PALETTE[j % 4], 0.4).t(np.sin(x) * (ra + .004), fl(ra), np.cos(x) * (ra + .004) * .80) for j, x in enumerate(np.radians(np.linspace(w0, w1, 26)))), M())
    return out


# ------------------------------------------------------------------ Sand
def sandton(P, N, seed=1, c=SANDF): return lin(c) * (0.90 + 0.16 * np.clip(N[:, 1:2], 0, 1) + 0.07 * rauschen(P, 1.6, seed, 2)[:, None])
def sandflaeche(fn, nu, nv, seed=1, c=SANDF, bahn=None):
    """Sandoberfläche aus fn(u, v); Texturbahnen quer zu v an den Reihen ausgerichtet."""
    def _bahnen(n, P): lv = np.linalg.norm(np.diff(P, axis=1), axis=-1).sum(1).mean(); return max(1, n // max(1, int(round(n * (bahn or je(voll=0.35, pc=0.8, q=1.6)) / max(lv, 1e-6)))))
    for nv in range(nv, nv + 9):   # Bahngrenzen müssen auf Reihen fallen, sonst zieht sich dort ein verschmierter Streifen durch den Sand
        u, v = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing='ij'); P = np.asarray(fn(u, v), float)
        if nv % _bahnen(nv, P) == 0: break
    p = P.reshape(-1, 3); f = bau._gitter(nu + 1, nv + 1); N = normalen(p, f)
    if N[:, 1].sum() < 0: N, f = -N, f[:, ::-1]
    lv = np.linalg.norm(np.diff(P, axis=1), axis=-1).sum(1).mean(); lu = np.linalg.norm(np.diff(P, axis=0), axis=-1).sum(0).max(); b = bahn or je(voll=0.35, pc=0.8, q=1.6); k = max(1, nv // max(1, int(round(nv * b / max(lv, 1e-6))))); hv = STREIFEN['sand'][3]
    m = M(p, N, uv('sand', (u * lu).ravel() * hv * k / max(lv, 1e-6), (v * k).ravel() * hv), None, None, f); m.C = sandton(p, N, seed, c); return m
def wehenring(hx, hz, b=0.5, h=0.22, seed=1, luecke=None, c=SANDF, auf=0.0):
    """Sandverwehung rund um einen rechteckigen Fuß (Halbmaße hx, hz). luecke = (Winkel, halbe Breite) in Grad: dort bleibt der Boden frei."""
    if fern(): return M()
    ec = [A(hx, hz), A(-hx, hz), A(-hx, -hz), A(hx, -hz), A(hx, hz)]; um = 4 * (hx + hz); s = np.r_[0, np.cumsum([np.linalg.norm(q - p) for p, q in zip(ec[:-1], ec[1:])])]; s /= s[-1]; ph = rng(seed).uniform(0, 6, 3)
    def fn(u, v):
        x = np.interp(u, s, [e[0] for e in ec]); z = np.interp(u, s, [e[1] for e in ec]); w = u * TAU; q = np.clip(0.55 + 0.25 * np.sin(2 * w + ph[0]) + 0.18 * np.sin(5 * w + ph[1]) + 0.10 * np.sin(11 * w + ph[2]), 0.10, 1.1)
        if luecke: d = np.degrees(np.arctan2(x, z)) - luecke[0]; d = np.abs((d + 180) % 360 - 180); q = q * np.clip((d - luecke[1]) / 25, 0.05, 1)
        nx, nz = (np.abs(x) > hx * 0.999) * np.sign(x), (np.abs(z) > hz * 0.999) * np.sign(z); a = np.maximum(np.hypot(nx, nz), 1); e = b * (0.35 + 0.8 * q) * v; return np.stack([x + nx / a * e - nx * 0.02, auf + h * q * (1 - v) ** 1.7 - 0.03 * v ** 2, z + nz / a * e - nz * 0.02], -1)
    return sandflaeche(fn, max(8, 4 * int(um / 4 / je(voll=0.12, pc=0.34, q=0.9))), je(voll=6, pc=2, q=1), seed, c)
def wehenkreis(r, b=0.3, h=0.16, seed=1, c=SANDF, auf=0.0):
    """Sandverwehung um einen runden Fuß."""
    if fern(): return M()
    ph = rng(seed).uniform(0, 6, 3)
    def fn(u, v): w = u * TAU; q = np.clip(0.55 + 0.28 * np.sin(2 * w + ph[0]) + 0.16 * np.sin(3 * w + ph[1]) + 0.08 * np.sin(7 * w + ph[2]), 0.10, 1.1); R = r * 0.98 + b * (0.35 + 0.8 * q) * v; return np.stack([np.sin(w) * R, auf + h * q * (1 - v) ** 1.7 - 0.03 * v ** 2, np.cos(w) * R], -1)
    return sandflaeche(fn, je(voll=48, pc=22, q=11), je(voll=6, pc=2, q=1), seed, c)
def wehe(lx, lz, h, seed=1, c=SANDF, grat=0.35, nu=None, nv=None):
    """Kleine Düne: flacher Luvhang, steilerer Leehang, geschwungener Grat bei grat (−1…1 in z); läuft unter dem Boden aus."""
    a, b, e = rng(seed).uniform(0, 6, 3); nu = nu or je(voll=56, pc=16, q=8, pcf=7, qf=5); nv = nv or je(voll=34, pc=10, q=6, pcf=5, qf=4)
    def fn(u, v):
        x = u * 2 - 1; s = v * 2 - 1; br = np.sqrt(np.clip(1 - x ** 2, 0, 1)) ** 0.8; z = s * (0.06 + 0.94 * br); g_ = grat + 0.16 * np.sin(x * 2.4 + a); k = np.where(s < g_, (s + 1) / (g_ + 1), (1 - s) / (1 - g_)); hh = np.where(s < g_, np.sin(np.clip(k, 0, 1) * np.pi / 2) ** 1.5, np.clip(k, 0, 1) ** 1.15); p = h * br ** 1.5 * (0.80 + 0.20 * np.sin(x * 3.1 + b)) * hh
        return np.stack([x * lx, p + 0.018 * h * np.sin(s * 34 + 3 * np.sin(x * 5 + e)) * hh * (S.art == 'voll') - 0.05 * (1 - hh) ** 4, z * lz], -1)
    return sandflaeche(fn, nu, nv, seed, c)


# ------------------------------------------------------------------ Feuer
def zunge(h, r, seed=1, c0='#fff2a8', c1='#ff6412'):
    a, b = rng(seed).uniform(0, 6, 2); m = dreh(spline([(0, 0), (r * 0.75, h * 0.06), (r, h * 0.24), (r * 0.62, h * 0.55), (r * 0.22, h * 0.82), (0, h)], je(voll=5, pc=2, q=1)), seg(12, 6, 4), 'weiss', '#ffffff', hart=180).stoff('flamme').verlauf(c0, c1); y = m.P[:, 1] / h; m.P[:, 0] += (np.sin(y * 4.2 + a) - np.sin(a)) * r * 0.55 * y; m.P[:, 2] += (np.sin(y * 3.6 + b) - np.sin(b)) * r * 0.55 * y; return m
def feuer(a, p, r, h, seed=1, glut_=True, funken=1, n=None):
    """Feuer aus Zungen in zwei flackernden Gruppen, Glutstücke, Funken. Fuß bei p."""
    g = rng(seed); n = n or je(voll=9, pc=6, q=4, pcf=2, qf=1); T = [M(), M()]
    for i in range(n): w = i * 2.4 + g.uniform(0, 0.6); q = 0 if i == 0 else r * np.sqrt(g.uniform(0.15, 0.62)); k = 1 - 0.55 * q / r; T[i % 2] = T[i % 2] + zunge(h * k * g.uniform(0.8, 1.0), r * (0.52 if i == 0 else 0.40) * (1 + max(0, 9 - n) * 0.06), seed + i).t(np.cos(w) * q, 0, np.sin(w) * q)
    for k, m in enumerate(T):
        if len(m.P): a.teil(m.t(*p), p, flackert(0.13 + 0.04 * k, 22 + 9 * k, ph=(0.37 * k + seed * 0.21) % 1))
    if glut_ and not fern():
        for i in range(je(voll=14, pc=5, q=0)): w = g.uniform(0, TAU); q = r * np.sqrt(g.uniform(0, 0.95)); s_ = r * g.uniform(0.12, 0.22); a += brocken_(s_, seed + 40 + i, ['#4a2a20', '#ff8a30', '#ff5a18'][i % 3]).stoff('atlas' if i % 3 == 0 else 'gluehen').t(p[0] + np.cos(w) * q, p[1] + s_ * 0.2, p[2] + np.sin(w) * q)
    if nah():
        for i in range(funken): f = sum((kristall(r * 0.045, r * 0.13, 4, 'flamme', '#ffd070').t(g.uniform(-0.5, 0.5) * r, g.uniform(0, 0.4) * h, g.uniform(-0.5, 0.5) * r) for _ in range(je(voll=5, pc=3, q=2))), M()); q = A(*p) + [0, h * 0.75, 0]; a.teil(f.t(*q), q, Motion('funken', bob=h * 0.55, bob_c=8, smax=1.0, ph=(0.5 * i + seed * 0.13) % 1))
def rauch(a, p, r, h, n=3, c='#d8c8b0', cyc=4, gross=2.2, mat='atlas'):
    for i in range(n if nah() else 0): a.teil(kugel(r, seg(10, 6, 5), 'weiss', c, sy=0.8).stoff(mat).t(*p), p, Motion('dampf', bob=h / 2, bob_c=cyc, smax=gross, ph=i / n))


# ------------------------------------------------------------------ Kleinzeug
def perlen(P, r, farben=PALETTE, n=8): return sum((kugel(r * (1.0 if i % 4 else 1.35), seg(n, 5, 4), *(lack(farben[i % len(farben)])[:1]), farben[i % len(farben)], lack(farben[i % len(farben)])[1]).t(*p) for i, p in enumerate(P)), M())
def edelstein(r, c=KARNEOL, d=None, n=6, fass=True, mat='atlas'):
    """Geschliffener Stein in Goldfassung, Vorderseite +z."""
    d = d or r * 0.6; m = dreh([(0, d), (r * 0.60, d * 0.85), (r * 0.92, d * 0.25)], n / max(S.q, 1e-6), 'weiss', c, 0.7, hart=5, streu=0).r(90, 0, 0); m.C = np.clip(m.C * (0.62 + 0.75 * np.clip(m.N @ norm(A(0.35, 0.75, 0.55)), 0, 1))[:, None], 0, 1)
    return m.stoff(mat) + (dreh([(r * 0.90, 0), (r * 1.18, 0), (r * 1.14, d * 0.36), (r * 0.90, d * 0.36)], seg(24, 10, 6), 'metall', GOLD, 1.0, hart=40).r(90, 0, 0) if fass and S.art != 'qf' else M())
def staender(h, r0, r1, seed=1, c=NACHTS, n=8, ringe=True, stoff='stein'):
    """Achteckiger Sockel aus dunklem Stein mit goldenen Bändern, Fries und getreppter Fußplatte; Oberkante h."""
    k = n / max(S.q, 1e-6); P = [(0, 0), (r0 * 1.16, 0), (r0 * 1.16, h * 0.055), (r0 * 1.02, h * 0.075), (r0 * 1.02, h * 0.14), (r0 * 0.88, h * 0.16), (r1 * 0.74, h * 0.80), (r1 * 0.92, h * 0.86), (r1, h * 0.92), (r1, h), (0, h)]; P = P if not fern() else [(0, 0), (r0 * 1.1, 0), (r1 * 0.8, h * 0.8), (r1, h), (0, h)]; m = ohne_unten(dreh(P, k, stoff, c, 0.12, hart=12, laengs=False, streu=0.03)).r(0, 180 / n, 0); m = wackel(m, 0.0015, 6) if S.art == 'voll' else m
    if not ringe or fern(): return m
    for y, q, b in ((0.107, r0 * 1.02, 0.026), (0.80, r1 * 0.75, 0.028), (0.96, r1, 0.022)): m = m + dreh([(q, h * (y - b)), (q + 0.014, h * (y - b * 0.6)), (q + 0.014, h * (y + b * 0.6)), (q, h * (y + b))] if S.art != 'q' else [(q + 0.012, h * (y - b)), (q + 0.012, h * (y + b))], k, 'metall', GOLD, 1.0, hart=20, laengs=False).r(0, 180 / n, 0)
    s_ = (r1 * 0.74 - r0 * 0.88) / (h * 0.64); rf = r0 * 0.88 + s_ * h * 0.28; hf = min(h * 0.20, rf * 0.62); return m + friesring(rf - s_ * hf / 2 + 0.006, h * 0.44, hf, 'gold', n, rf + s_ * hf / 2 + 0.006, w0=180 / n, w1=360 + 180 / n)   # Ecken des Frieses auf den Ecken des Sockels
def ankh(h=0.5, d=0.05, c=GOLD, stein_=TUERKIS):
    """Vollplastisches Henkelkreuz, Fuß y = 0, Mitte z = 0."""
    w = np.linspace(-np.pi / 2 + 0.28, 1.5 * np.pi - 0.28, je(voll=30, pc=14, q=8)); st = 'metall' if edel(c) else 'email'; m = rohr(np.stack([np.cos(w) * h * 0.175 * (1 - 0.18 * np.clip(-np.sin(w), 0, 1)), h * 0.745 + np.sin(w) * h * 0.225, 0 * w], 1), d * 0.48, seg(12, 6, 4), st, c, 1.0)
    sp = lambda L: rohr([(x * h, y * h, 0) for x, y in L], lambda t: d * (0.42 + 0.30 * t), seg(12, 6, 4), st, c, 1.0); m = m + sp([(0, .54), (0, .25), (0, 0)]) + sum((sp([(0, .515), (s_ * .13, .515), (s_ * .27, .515)]) for s_ in (-1, 1)), M()); e = edelstein(d * 0.62, stein_).t(0, h * 0.515, d * 0.40)
    return m + (e + e.r(0, 180, 0) if nah() else M())
def gefaess(prof, c=KARNEOL, n=28, baender=(), stoff='email', g=0.35, henkel=None, rille=0.0, ecken=()):
    """Gedrehtes Gefäß mit Bändern [(y, Breite, Farbe oder Streifen)] und Henkeln [(Punkte, Dicke)] an beiden Seiten. prof von unten nach oben, danach innen hinab."""
    P = np.asarray(prof, float); m = ohne_unten(dreh(spline(P, je(voll=5, pc=2, q=1) + (S.misch > 0), ecken), seg(n, max(8, n // 3), 6), stoff, c, g, hart=70, laengs=False, mod=(lambda th, y: 1 + rille * np.sin(y * 260)) if rille and S.art == 'voll' else None)); i = int(np.argmax(P[:, 1])) + 1; fein_ = spline(P[:i], 6); R = lambda y: float(np.interp(y, fein_[:, 1], fein_[:, 0]))
    for y, b, f in baender if not fern() else ():
        if f in STREIFEN: m = m + friesring(R(y - b / 2) + 0.004, y, b, f, je(voll=n, pc=max(8, n // 3), q=6), R(y + b / 2) + 0.004)
        else: st, gg = lack(f); m = m + dreh([(R(y - b / 2) + 0.001, y - b / 2), (R(y) + 0.006, y), (R(y + b / 2) + 0.001, y + b / 2)], seg(n, max(8, n // 3), 6), st, f, gg, hart=80, laengs=False)
    for L, d in henkel or (): q = rohr(spline([(x, y, 0) for x, y in L], je(voll=5, pc=2, q=1) + (S.misch > 0)), d, seg(9, 5, 3), 'metall' if not edel(c) else 'email', GOLD if not edel(c) else LAPIS, 1.0); m = m + q + q.sx()
    return m
_gefaess_glatt = gefaess
def gefaess(prof, c=KARNEOL, n=28, baender=(), stoff='email', g=0.35, henkel=None, rille=0.0, ecken=()):
    """Wie oben; Schriftbänder folgen in Teilringen der Wölbung, Ecke auf Ecke mit dem Gefäß, statt darin zu versinken."""
    m = _gefaess_glatt(prof, c, n, [b for b in baender if b[2] not in STREIFEN], stoff, g, henkel, rille, ecken); B = [b for b in baender if b[2] in STREIFEN]
    if fern() or not B: return m
    Q = np.asarray(prof, float)[:, :2]; i = int(np.argmax(Q[:, 1])) + 1; fe = spline(Q[:i], 6); R = lambda y: float(np.interp(y, fe[:, 1], fe[:, 0])); k = je(voll=4, pc=2, q=2); nr = je(voll=n, pc=max(8, n // 3), q=6); auf = .003 + .012 * R(np.mean([b[0] for b in B])) * (S.art != 'voll')
    for yb, h, f in B:
        for q in range(k): o, u = yb + h / 2 - h * q / k, yb + h / 2 - h * (q + 1) / k; m = m + friesring(R(u) + auf, (o + u) / 2, h / k, f, nr, R(o) + auf, v0=q / k, v1=(q + 1) / k, wdh=max(1, round(TAU * R(yb) * STREIFEN[f][3] / h / STREIFEN[f][2] * 4)) / 4).r(0, 90, 0)
    return m

"""Bewegungen für Kreaturen: Zwei-Knochen-Beine mit festen Fußpunkten, Gangarten, Posen. Winkel in Grad (x vor/zurück, y drehen, z seitlich)."""
import numpy as np
from wesen import V3, quats, qm, rm, norm
TAU = 2 * np.pi
sin, cos = np.sin, np.cos


def matq(M):
    """Drehmatrizen (n,3,3) → Quaternionen x, y, z, w."""
    n = len(M); q = np.empty((n, 4)); T = M[:, 0, 0] + M[:, 1, 1] + M[:, 2, 2]; K = np.stack([M[:, 0, 0], M[:, 1, 1], M[:, 2, 2], T], 1).argmax(1)
    for i in range(n):
        m, k = M[i], K[i]
        if k == 3: s = np.sqrt(max(T[i] + 1, 1e-12)) * 2; q[i] = (m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s, s / 4
        else: a, b, c = k, (k + 1) % 3, (k + 2) % 3; s = np.sqrt(max(1 + m[a, a] - m[b, b] - m[c, c], 1e-12)) * 2; v = np.zeros(4); v[a] = s / 4; v[b] = (m[b, a] + m[a, b]) / s; v[c] = (m[c, a] + m[a, c]) / s; v[3] = (m[c, b] - m[b, c]) / s; q[i] = v
    for i in range(1, n):
        if q[i] @ q[i - 1] < 0: q[i] = -q[i]
    return q


def rahmen(t, pol): n = pol - t * (pol * t).sum(-1, keepdims=True); n = norm(n); return np.stack([t, n, np.cross(t, n)], -1)


def gelenk(w, name, oben, unten, p):
    """Knie zwischen zwei Knochen setzen, die bisher direkt verbunden waren."""
    w.K.insert(w.K.index(unten), name); w.E[name] = oben; w.E[unten] = name; w.P[name] = V3(*p); return name


def bein(w, a, b, ende, fuss=None, pol=(0, 0, 1)):
    """Bein anmelden: a Hüfte, b Knie, ende = Fußpunkt in Ruhe (oder Name des Fußknochens)."""
    if not hasattr(w, 'beine'): w.beine = {}
    if isinstance(ende, str): fuss = ende; ende = w.P[ende]
    w.beine[fuss or b] = dict(a=a, b=b, e=V3(*ende), f=fuss, pol=V3(*pol)); return fuss or b


def ruhig(u, pw, grenze=60.0, f=5):
    """Kniepol pw (senkrecht auf u) glätten, wo er in einem Bild um mehr als grenze Grad umschlägt (Bein fast in Polrichtung gestreckt): dreht dann über 2f+1 Bilder um u herum."""
    n = len(pw)
    if n < 4 or (np.degrees(np.arccos(np.clip((pw[1:] * pw[:-1]).sum(1), -1, 1))) < grenze).all(): return pw
    r = pw.copy()
    for i in range(1, n): r[i] = norm(r[i - 1] - u[i] * (r[i - 1] @ u[i]))   # mitgeführte Bezugsrichtung
    s = np.cross(u, r); w = np.unwrap(np.arctan2((pw * s).sum(1), (pw * r).sum(1))); z = w.copy()
    for i in np.where(np.abs(np.diff(w)) > np.radians(grenze))[0]: a, b = max(0, i - f), min(n - 1, i + 1 + f); q = np.linspace(0, 1, b - a + 1); z[a:b + 1] = w[a] + (w[b] - w[a]) * q * q * (3 - 2 * q)
    return r * np.cos(z)[:, None] + s * np.sin(z)[:, None]


def ik(w, clip, off={}, kipp={}, staerke=None):
    """Alle Beine so stellen, dass die Füße an ihren Punkten bleiben. off: Fuß → (n,3) Versatz in der Welt, kipp: Fuß → Neigung in Grad (x), staerke: 0…1 je Zeitpunkt (0 = Beine frei mitdrehen).
    Das Beingerüst hängt an der Scharnierachse des Knies: So kippen stark gewinkelte Käfer- und Skorpionbeine nicht um 180 Grad, wenn das Knie über der Hüfte steht."""
    c = w.clips[clip]; n = len(c['t']); R, T = w.welt(c)
    for k, B in w.beine.items():
        a, b, f = B['a'], B['b'], B['f']; e = w.E[a]; U, _, Vt = np.linalg.svd(R[e]); Rp = U @ Vt; H = T[e] + np.einsum('nij,j->ni', R[e], w.P[a] - w.P[e]); l1, l2 = np.linalg.norm(w.P[b] - w.P[a]), np.linalg.norm(B['e'] - w.P[b]); E = np.tile(B['e'], (n, 1)) + off.get(k, 0)
        if staerke is not None: E = E * staerke[:, None] + (T[e] + np.einsum('nij,j->ni', R[e], B['e'] - w.P[e])) * (1 - staerke[:, None])
        d = E - H; L = np.linalg.norm(d, axis=1); u = d / np.maximum(L, 1e-9)[:, None]; L = np.clip(L, abs(l1 - l2) * 1.02 + 1e-4, (l1 + l2) * .9985); u0 = norm(B['e'] - w.P[a]); p0 = w.P[b] - w.P[a]; p0 = p0 - u0 * (p0 @ u0); p0 = norm(p0) if np.linalg.norm(p0) > .05 * l1 else norm(B['pol'] - u0 * (B['pol'] @ u0)); pw = np.einsum('nij,j->ni', Rp, p0); pw = ruhig(u, norm(pw - u * (pw * u).sum(1, keepdims=True)))
        x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = np.sqrt(np.maximum(l1 * l1 - x * x, 0)); Kn = H + u * x[:, None] + pw * h[:, None]; Z = H + u * L[:, None]; g0 = np.cross(u0, p0)[None]; gw = np.cross(u, pw)
        Ra = rahmen(norm(Kn - H), gw) @ rahmen(norm(w.P[b] - w.P[a])[None], g0)[0].T; Rb = rahmen(norm(Z - Kn), gw) @ rahmen(norm(B['e'] - w.P[b])[None], g0)[0].T; c['rot'][a] = matq(np.swapaxes(Rp, 1, 2) @ Ra); c['rot'][b] = matq(np.swapaxes(Ra, 1, 2) @ Rb)
        if f:
            g = np.arctan2(Rp[:, 0, 2], Rp[:, 2, 2]) * (staerke is None); Rf = rm(quats(np.stack([np.broadcast_to(kipp.get(k, 0.0), n), np.degrees(g), 0 * g], 1)))
            if staerke is not None: q = staerke[:, None, None]; U, _, Vt = np.linalg.svd(Rf * q + Rp * (1 - q)); Rf = U @ Vt
            c['rot'][f] = matq(np.swapaxes(Rb, 1, 2) @ Rf)


def leer(w, name, T, ruhe=None):
    n = int(round(T * 30)) + 1; w.clips[name] = dict(t=np.linspace(0, T, n), rot={}, pos={}, scl={}); p = np.linspace(0, 1, n)
    if ruhe: w.schieb(name, 'Root', lambda p: ruhe)
    return p


def tritt(p, schritt, hub, stand=.6, fuss=30, zeh=0.0):
    """Fußbahn eines Schritts: (Versatz z, Höhe, Neigung) über die Phase p."""
    p = np.asarray(p) % 1.0; st = p < stand; q = np.clip((p - stand) / (1 - stand), 0, 1); s = q * q * (3 - 2 * q); z = np.where(st, schritt * (1 - 2 * p / stand), schritt * (-1 + 2 * s)); y = np.where(st, 0, hub * sin(np.pi * q) ** .8); k = np.where(st, fuss * np.clip((p / stand - .72) / .28, 0, 1) ** 2, fuss * (1 - q * 1.6) * (q < .625) - fuss * .5 * np.clip((q - .5) / .5, 0, 1)); k = np.where(st & (p < stand * .15), -fuss * .5 * (1 - p / (stand * .15)), k); return z, y + zeh * np.maximum(sin(np.radians(k)), -.35 * sin(np.radians(k))), k


def gang(w, name, T, schritt, hub, phasen, stand=.6, fuss=30, seit=0.0, lauf=None, zeh=0.0):
    """Clip mit Schritten füllen; phasen: Fuß → Phasenversatz. lauf(p) legt vorher die Körperbewegung an."""
    p = leer(w, name, T)
    if lauf: lauf(p)
    off, ki = {}, {}
    for k, ph in phasen.items(): z, y, a = tritt(p + ph, schritt, hub, stand, fuss, zeh); off[k] = np.stack([0 * z + seit * np.sign(w.beine[k]['e'][0]), y, z], 1); ki[k] = a
    ik(w, name, off, ki)


def posen(w, name, T, L, fuesse=None, frei=None):
    """Clip aus Posen (Zeit in Sekunden). Fußversatz als 'Fuss:<Name>': (x, y, z); frei = [(Zeit, 0…1)] löst die Füße vom Boden."""
    P = [(t / T, {k: v for k, v in p.items() if not k.startswith('Fuss:')}) for t, p in L]; w.neu(name, T, P)
    if hasattr(w, 'beine') and fuesse is not False:
        from wesen import weichkurve
        t = w.clips[name]['t'] / T; Z = np.array([a / T for a, _ in L]); off, ki = {}, {}
        for k in w.beine:
            last = (0, 0, 0); la = 0.0; V, A = [], []
            for _, p in L: last = p.get('Fuss:' + k, last); la = p.get('Fuss:' + k + ':k', la); V.append(last); A.append([la])
            off[k] = weichkurve(Z, np.array(V, float), t); ki[k] = weichkurve(Z, np.array(A, float), t)[:, 0]
        s = None
        if frei: s = weichkurve(np.array([a / T for a, _ in frei]), 1 - np.array([[b] for _, b in frei], float), t)[:, 0]
        ik(w, name, off, ki, s)


def stehen(w, name='Idle', wippen=.006, seit=.010):
    """Atmen und Gewicht verlagern, Füße bleiben stehen."""
    g = w.gr; w.schieb(name, 'Root', lambda p: (seit * g * sin(p * TAU), wippen * g * (sin(p * TAU * 2) - 1), 0 * p)); ik(w, name)

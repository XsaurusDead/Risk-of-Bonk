"""Fachwerk und Dächer: Putzflächen mit Öffnungen, Balken, Biberschwanz-Dächer mit einzeln liegenden Ziegeln, Fenster, Ziegelkamin."""
import numpy as np
from bau import *
from ding import *
from natur import norm, rampe, halme, bluete, blaetter
from gestein import rauschen, brocken, mauerstein, MOOS

SCHEIBE = np.array([0.965, 0.665, 0.205])   # linear; genau dieser Farbbereich leuchtet im Spiel nachts


def kantholz(L, b, d, f=0.014, stoff='eiche', c=None, teil=0, skal=1.0):
    """Balken entlang x mit gefasten Längskanten: 8 Seitenflächen, sehr sparsam (Spielfassungen)."""
    f = min(f, b * 0.3, d * 0.3); h, t = b / 2, d / 2; R = np.array([[h - f, t], [h, t - f], [h, -t + f], [h - f, -t], [-h + f, -t], [-h, -t + f], [-h, t - f], [-h + f, t]]); n = max(1, teil or int(np.ceil(L / 1.6))); X = np.linspace(-L / 2, L / 2, n + 1); P, N, U, C, F = [], [], [], [], []; u0, v = zuf(), 0.0; T = 1 + zuf(-0.09, 0.09); k = 0
    for i in range(8):
        a, e = R[i], R[(i + 1) % 8]; l = np.linalg.norm(e - a); no = np.array([-(e - a)[1], (e - a)[0]]) / l; no = no if no @ (a + e) > 0 else -no; q = np.concatenate([np.c_[X, np.tile(a, (n + 1, 1))], np.c_[X, np.tile(e, (n + 1, 1))]]); P.append(q); N.append(np.tile([0, *no], (2 * n + 2, 1))); U.append(uv(stoff, np.r_[X, X], np.r_[np.full(n + 1, v), np.full(n + 1, v + l)], u0, skal)); C.append(np.full((2 * n + 2, 3), T * (1.22 if i % 2 == 0 else 1.0))); v += l
        j = np.arange(n) + k; F += [np.stack([j, j + 1, j + n + 2], 1), np.stack([j, j + n + 2, j + n + 1], 1)]; k += 2 * n + 2
    for s in (-1, 1): P.append(np.c_[np.full(8, s * L / 2), R]); N.append(np.tile([s, 0, 0.0], (8, 1))); U.append(uv(stoff, R[:, 0] * 0.35, R[:, 1] + d, u0 + 0.37, skal)); C.append(np.full((8, 3), T * 0.8)); F.append(np.array([[0, i, i + 1] for i in range(1, 7)]) + k); k += 8
    P, N, F = np.concatenate(P), np.concatenate(N), np.concatenate(F); fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); um = (fn * N[F[:, 0]]).sum(1) < 0; F[um] = F[um][:, ::-1]; m = M(P, N, np.concatenate(U), np.clip(np.concatenate(C), 0, None), None, F); return m.f(c) if c else m


def abnutzen(m, b, d):
    """Handbehauen: leichte Wellen in den Flächen, Kerben und Abrieb an den Kanten."""
    P = m.P; o = S.rng.uniform(0, 50, 3); k = np.clip((np.abs(P[:, 1]) / (b / 2) + np.abs(P[:, 2]) / (d / 2)) - 1.45, 0, 1) * 1.8; w = rauschen(P + o, 5.0, 3, 2); e = np.clip(rauschen(P + o, 9.0, 4, 2) - 0.15, 0, 1) * k; am = min(b, d); T = P * [0, 1, 1]; T = T / np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); m = m.kopie(); m.P = P + T * (am * (0.030 * w - 0.20 * e))[:, None]; m.C = m.C * (1 + 0.35 * e)[:, None]; fn = normalen_weich(m); m.N = fn; return m


def normalen_weich(m):
    """Normalen neu berechnen, aber harte Kanten (getrennte Punkte) über gleiche Lage und ähnliche alte Normale verbinden."""
    f = np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]]); K = np.c_[np.round(m.P * 5e4).astype(np.int64), np.round(m.N * 1.5).astype(np.int64)]; _, inv = np.unique(K, axis=0, return_inverse=True); inv = inv.reshape(-1); N = np.zeros((inv.max() + 1, 3))
    for i in range(3): np.add.at(N, inv[m.F[:, i]], f)
    return norm(N[inv])


def balken(p, q, b=0.18, d=0.12, c=None, n=(0, 0, 1), f=0.016, stoff='eiche', krumm=0.0, seg=1, skal=1.0, fein=False):
    """Balken von p nach q, Breite b in der Ebene senkrecht zu n, Tiefe d entlang n (Vorderseite bei +d)."""
    p, q, n = (np.asarray(v, float) for v in (p, q, n)); L = np.linalg.norm(q - p); x = (q - p) / L; n = norm(n); n = n if abs(n @ x) < 0.98 else np.array([1.0, 0, 0]) if abs(x[0]) < 0.9 else np.array([0, 1.0, 0]); n = norm(n - x * (n @ x)); y = np.cross(n, x); m = abnutzen(quader(L, b, d, stoff, f, 0, None, skal=skal, bs=2, tl=0.055), b, d) if S.art == 'voll' and fein else quader(L, b, d, stoff, f, 0, None, skal=skal, bs=1, tl=max(0.12, L / 7)) if S.art == 'voll' else kantholz(L, b, d, f, stoff, None, skal=skal) if S.art == 'pc' else quader(L, b, d, stoff, 0, 0, None, skal=skal)
    if krumm and S.art == 'voll': m.P[:, 1] += krumm * np.sin((m.P[:, 0] / L + 0.5) * np.pi)
    m = m.mat(np.stack([x, y, n], 1)).t(*((p + q) / 2 + n * d / 2)); return m.f(c) if c else m


def putzflaeche(form, cell=0.28, c='#f6ead0', c2='#dcc498', wellig=0.006, seed=1, stoff='putz'):
    """Putz auf einem shapely-Vieleck in der xy-Ebene (Außenseite +z), fein geteilt für weiche Schatten."""
    import shapely.geometry as sg; import shapely; cell = cell * je(voll=0.62, pc=1.6, q=3.0, pcf=9, qf=9); x0, y0, x1, y1 = form.bounds; nx, ny = max(1, int(np.ceil((x1 - x0) / cell))), max(1, int(np.ceil((y1 - y0) / cell))); P, F = [], []; n = 0
    for i in range(nx):
        for j in range(ny):
            b = sg.box(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, x0 + (x1 - x0) * (i + 1) / nx, y0 + (y1 - y0) * (j + 1) / ny).intersection(form)
            for t in getattr(b, 'geoms', [b]):
                if t.geom_type != 'Polygon' or t.area < 1e-5: continue
                Q = np.array(t.exterior.coords)[:-1]
                if not t.exterior.is_ccw: Q = Q[::-1]
                f = earcutq(Q) if len(Q) > 3 else np.array([[0, 1, 2]]); P.append(Q); F.append(f + n); n += len(Q)
    P = np.concatenate(P); F = np.concatenate(F); K = np.round(P * 2e3).astype(np.int64); _, i, inv = np.unique(K, axis=0, return_index=True, return_inverse=True); P = P[i]; F = inv.reshape(-1)[F]; Q = np.c_[P, np.zeros(len(P))]; z = rauschen(Q, 2.2, seed, 2); Q[:, 2] = wellig * z; hz = (y1 - y0) / ny; N = norm(np.tile([0, 0, 1.0], (len(P), 1)) + 0.03 * np.c_[rauschen(Q, 3.0, seed + 1, 2), rauschen(Q, 3.0, seed + 2, 2), z * 0]); sk = STREIFEN[stoff][3] / hz; m = M(Q, N, uv(stoff, Q[:, 0], Q[:, 1] - y0, 0.1, sk), None, None, F)   # eine Zellreihe = ein Texturstreifen: keine Falten im Dreieck
    t = np.clip((Q[:, 1] - y0) / max(1e-6, y1 - y0) + 0.10 * z, 0, 1)[:, None]; m.C = np.clip(lin(c2) * (1 - t ** 0.55) + lin(c) * t ** 0.55, 0, 1); return m


def loch(form, L):
    import shapely.geometry as sg
    for x0, y0, x1, y1 in L: form = form.difference(sg.box(x0, y0, x1, y1))
    return form


# ------------------------------------------------------------------ Ziegel
def _ziegelform(art):
    """Ein Biberschwanz: Breite 1 (x), Länge 1 (−y nach unten), Dicke 1 (z); Unterkante gerundet."""
    if art == 'voll':
        nx = 4; x = np.linspace(-0.5, 0.5, nx + 1); un = -1 + 0.20 * (1 - np.sqrt(np.maximum(0, 1 - (np.abs(x) * 1.98) ** 2.4))); R = []; B = [(0.0, 0.0), (0.94, 0.0), (1.0, -0.35), (1.0, -1.0)]
        for t, z in B: R.append(np.stack([x, un * t, np.full(nx + 1, z) + (0.10 if t < 0.99 else 0.06) * (1 - (2 * x) ** 2)], 1))
        P = np.concatenate(R); w = nx + 1; F = [q for j in range(len(B) - 1) for i in range(nx) for q in ([j * w + i, (j + 1) * w + i, (j + 1) * w + i + 1], [j * w + i, (j + 1) * w + i + 1, j * w + i + 1])]
        for s, o in ((0, 0), (1, nx)):   # Seitenkanten
            k = len(P); q = P[[o, w + o]]; P = np.vstack([P, q, q - [0, 0, 1.0]]); F += [f[::-1] if s else f for f in ([k, k + 2, k + 1], [k + 1, k + 2, k + 3])]
    elif art == 'pc': P = np.array([[-.5, 0, 0], [.5, 0, 0], [-.5, -.86, 0], [.5, -.86, 0], [-.22, -1, 0.05], [.22, -1, 0.05], [-.5, -.86, -1], [.5, -.86, -1], [-.22, -1, -1], [.22, -1, -1]], float); F = [[0, 2, 1], [1, 2, 3], [2, 4, 5], [2, 5, 3], [2, 6, 4], [4, 6, 8], [4, 8, 5], [5, 8, 9], [5, 9, 3], [3, 9, 7]]
    else: P = np.array([[-.5, 0, 0], [.5, 0, 0], [-.5, -1, 0], [.5, -1, 0], [-.5, -1, -1], [.5, -1, -1]], float); F = [[0, 2, 1], [1, 2, 3], [2, 4, 3], [3, 4, 5]]
    return P, np.array(F)


def ziegeldach(ort, laenge, l, reihen, spalten, farben, seed=1, dicke=0.030, ueb=1.42, moos=0.0, stoff='ziegel', hub=0.020, spalt=0.96, breite=None):
    """Ziegel auf einer Fläche: ort(s, x) -> (P, T, N) mit s = Weg vom First zur Traufe (0..laenge) und x quer (0..l).
    breite(s) = (x0, x1) je Reihe (für Walme). Jeder Ziegel liegt einzeln, leicht schief und in eigener Farbe."""
    g = np.random.default_rng(seed); r_, s_ = max(3, int(round(reihen * je(voll=1, pc=0.8, q=0.62, pcf=0.3, qf=0.22)))), max(2, int(round(spalten * je(voll=1, pc=0.72, q=0.5, pcf=0.2, qf=0.14)))); V, F = _ziegelform('voll' if S.art == 'voll' else 'pc' if S.art == 'pc' else 'q'); PP, NN, CC, UU, FF = [], [], [], [], []; h = laenge / r_; n = 0; Cf = [lin(c) for c in farben]
    for i in range(r_):
        s1 = (i + 1) * h; x0, x1 = breite(s1 - 0.5 * h) if breite else (0, l); z = s_ if not breite else max(1, int(round(s_ * (x1 - x0) / l))); b = (x1 - x0) / z; ver = 0.5 * (i % 2)
        for j in range(-1 if ver else 0, z):
            a, e = x0 + (j + ver) * b, x0 + (j + 1 + ver) * b; a, e = max(a, x0), min(e, x1)
            if e - a < 0.2 * b: continue
            xm = (a + e) / 2; P0, T, N = ort(s1 - h, xm); P1 = ort(min(s1, laenge), xm)[0]; T = P1 - P0; Lh = np.linalg.norm(T); T = T / Lh; N = norm(N - T * (N @ T)); X = np.cross(N, T); X = X * -1 if False else X; w = g.normal(0, 0.018); X, T2 = X * np.cos(w) + T * np.sin(w), T * np.cos(w) - X * np.sin(w); d = dicke * g.uniform(0.9, 1.25); Lz = Lh * ueb; k = N * (hub + g.uniform(0, 0.007))
            Q = P1 + T2 * (g.uniform(-0.012, 0.012)) + k + X * (V[:, 0:1] * (e - a) * spalt) - T2 * ((V[:, 1:2] + 1) * Lz) + N * (V[:, 2:3] * d) - N * ((V[:, 1:2] + 1) * d * 1.05); PP.append(Q); c = Cf[int(g.integers(len(Cf)))] * g.uniform(0.84, 1.16); f = np.ones((len(V), 1)) * (1.06 - 0.34 * np.clip(V[:, 1:2] + 1, 0, 1)); f[V[:, 2] < -0.3] *= 0.72; f[V[:, 1] < -0.92] *= 1.08; C = c * f
            if moos: q = np.clip((rauschen(P1[None] * [1, 1.6, 1], 0.75, seed + 3, 3)[0] + 0.55 * (s1 / laenge - 0.6) - (1 - moos * 1.6)) * 2.6, 0, 1) * (0.4 + 0.6 * np.clip(-V[:, 1:2], 0, 1)); C = C * (1 - q) + lin('#7ea83c') * q
            CC.append(C); UU.append(uv(stoff, V[:, 0] * (e - a) + g.uniform(0, 1), V[:, 1] * h * 0.4 + g.uniform(0, 1), 0, 0.6)); FF.append(F + n); n += len(V)
    P = np.concatenate(PP); F = np.concatenate(FF); fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); nr = np.zeros(1)
    mi = ort(laenge / 2, l / 2)[2]; o = F[:2]; 
    if (np.cross(P[o[0, 1]] - P[o[0, 0]], P[o[0, 2]] - P[o[0, 0]]) @ ort(0.5 * h, (breite(0.5 * h)[0] + breite(0.5 * h)[1]) / 2 if breite else 0.5 * l)[2]) < 0: F = F[:, ::-1]
    N = normalen(P, F) if S.art == 'voll' else None; m = M(P, N if N is not None else np.zeros_like(P), np.concatenate(UU), np.clip(np.concatenate(CC), 0, 1), None, F)
    if N is None: m = kanten(m)
    return m


def kanten(m):
    """Harte Kanten: jedes Dreieck bekommt die eigene Normale (Ecken gleicher Richtung werden geteilt)."""
    f = np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]]); f = f / np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-12); K = np.c_[m.F.ravel(), np.round(np.repeat(f, 3, 0) * 20).astype(int)]; _, i, inv = np.unique(K, axis=0, return_index=True, return_inverse=True); v = m.F.ravel()[i]; return M(m.P[v], np.repeat(f, 3, 0)[i], m.U[v], m.C[v], m.G[v], inv.reshape(-1, 3), m.K.copy())


def firstziegel(p, q, r=0.13, n=14, c=('#e0603a', '#f0805a'), seed=1, stoff='ziegel'):
    """Halbrunde Firstziegel von p nach q, jeder etwas unter den nächsten geschoben."""
    g = np.random.default_rng(seed); p, q = np.asarray(p, float), np.asarray(q, float); L = np.linalg.norm(q - p); x = (q - p) / L; z = max(2, int(round(n * je(voll=1, pc=0.7, q=0.45, pcf=0.1, qf=0.1)))); out = M(); l = L / z; Y = np.array([0, 1.0, 0]); Y = norm(Y - x * (Y @ x)); Z = np.cross(x, Y)
    for i in range(z):
        R = lambda t: r * (1.0 + 0.10 * (1 - t) + 0.10 * (t < 0.06)); m = rohr([(0, 0, 0), (l * 0.05, 0, 0), (l * 0.5, 0, 0), (l * 1.10, 0, 0)] if S.art == 'voll' else [(0, 0, 0), (l * 1.06, 0, 0)], R, je(voll=16, pc=8, q=6, pcf=4, qf=4) / max(S.q, 1e-6), stoff, c[int(g.integers(len(c)))]); m.C = m.C * g.uniform(0.88, 1.1); out = out + m.mat(np.stack([x, Y, Z], 1)).t(*(p + x * l * i))
    return out


def ziegelkamin(b, t, h, reihen, farben=('#c8866a', '#b87258', '#d89a7c', '#a8644e'), seed=1, kappe='#7a5a54'):
    """Gemauerter Kamin, Boden bei 0."""
    g = np.random.default_rng(seed); out = quader(b - 0.05, h, t - 0.05, 'stein', 0, None, '#a8947c', bs=1, kante=0).t(0, h / 2, 0); r_ = reihen if S.art != 'q' else reihen // 2
    if not fern():
        for i in range(r_):
            y = h * (i + 0.5) / r_; hh = h / r_ / 2 - 0.008
            for s in (-1, 1):
                for (l, tt, ax) in ((b, t, 0), (t, b, 1)):
                    n = 2 if S.art != 'q' else 1; v = 0.25 * (1 if i % 2 else -1) * (1 if ax == 0 else -1)
                    xs = [-0.5, v * 0.5, 0.5] if n == 2 else [-0.5, 0.5]
                    for a, e in zip(xs[:-1], xs[1:]): m = quader((e - a) * l - 0.012, 2 * hh, 0.07, 'ziegel', 0.010, 0, farben[int(g.integers(len(farben)))], bs=1).t((a + e) / 2 * l, y, tt / 2 - 0.035 + g.uniform(0, 0.012)); out = out + m.r(0, (0 if s > 0 else 180) + (90 if ax else 0), 0)
    out = out + quader(b + 0.16, 0.10, t + 0.16, 'stein', 0.02, 0, '#cbbda4').t(0, h + 0.05, 0) + quader(b + 0.24, 0.12, t + 0.24, 'stein', 0.025, 0, kappe).t(0, h + 0.16, 0) + quader(b + 0.06, 0.10, t + 0.06, 'stein', 0.02, 0, '#cbbda4').t(0, h + 0.27, 0) + quader(b - 0.16, 0.02, t - 0.16, 'erde', 0, 0, '#3a2c2c', bs=1).t(0, h + 0.325, 0); return out


def scheibe(w, h, z=0.0, n=2):
    """Leuchtende Fensterscheibe w × h (Außenseite +z), leicht gewölbt geteilt, Farbe genau wie das Spiel sie erwartet."""
    nx, ny = (n * 2, n * 2) if S.art != 'q' else (n, n); m = flaeche(lambda u, v: np.stack([(u - 0.5) * w, (v - 0.5) * h, u * 0 + z], -1), nx / max(S.q, 1e-6), ny / max(S.q, 1e-6), 'weiss', None, beid=False, minu=nx, minv=ny, streu=0); m.C = np.tile(SCHEIBE, (len(m.P), 1))
    if np.cross(m.P[m.F[0, 1]] - m.P[m.F[0, 0]], m.P[m.F[0, 2]] - m.P[m.F[0, 0]])[2] < 0: m.F = m.F[:, ::-1]
    m.N = np.tile([0, 0, 1.0], (len(m.P), 1)); return m.stoff('fenster')

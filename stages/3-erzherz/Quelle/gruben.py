"""Bauteile der Kohlemine: Rundholz, Kantholz mit Eisenbändern, Bolzen, Seile, Ketten, Kohlebrocken, Kristallstäbe, Tropfstein, Schrauben, Räder."""
import contextlib
from teile import *
from natur import *
from gestein import *
from dach import *
import bau

HOLZ, HOLZ2, DUNKEL, BLASS = '#eee0d0', '#fff2e4', '#b4a090', '#fff8ec'          # Tönung auf Streifen eiche
ALTH, ALTH2, MORSCH = '#c8a890', '#a08878', '#8a7a68'                             # Tönung auf Streifen altholz
EIS, EIS2, EIS3, STAHL = '#6c7894', '#454e68', '#9aa6be', '#c6cedc'               # Streifen eisen: Beschlag, dunkel, hell, blank
MESSING, ROT, PETROL, PETROL2 = '#e0a040', '#c8402c', '#2aa49a', '#1c7674'
FELS, FELS2, NAVY, KOHLE = '#857c78', '#57535c', '#464b59', '#5a5966'
AQ, AQ2, AQT = '#66e6e0', '#d6fffa', '#1d8a92'; LI, LI2, LIT = '#a85cf0', '#f0d0ff', '#4a2290'


import gestein as _G
_teilen0 = _G._teilen; TEIL = [1.0]
_G._teilen = lambda P, N, X, F, lang: _teilen0(P, N, X, F, lang * TEIL[0])      # Feinheit der Felsunterteilung steuerbar


_uv0 = bau.uv
def _uv(stoff, u, v, u0=None, skal=1.0, band=False):
    """Spielfassungen: Ein Brett aus nur vier Ecken darf die Spiegelachse des Holzstreifens nicht überqueren, sonst verschmiert die Maserung quer."""
    if stoff in ('eiche', 'altholz') and not band and S.art != 'voll' and np.size(v) and len(np.unique(np.round(v, 4))) <= 5:
        hv = STREIFEN[stoff][3] / skal; v = np.asarray(v, float); lo, w = v.min(), np.ptp(v); v = lo % max(hv - w, 1e-6) + (v - lo) if w < hv else (v - lo) * (hv / w)
    return _uv0(stoff, u, v, u0, skal, band)
import dach as _D
bau.uv = _D.uv = _uv


def fels(halb, seed=1, ecken=13, c=FELS, c2=FELS2, fase=0.075, fein=1.5, klein=False, **k):
    """Grubenfels in sparsamen Spielfassungen: wie klotz, aber gröber unterteilt; klein = Beistein."""
    a, q, t = S.art, S.q, TEIL[0]; TEIL[0] = fein if a == 'voll' else 99.0; b = {'pc': 'pcm', 'q': 'pcm'}.get(a, a) if klein else {'q': 'pcm'}.get(a, a); S.art = b; S.q = STUFEN[b][0]; ecken = max(3, int(round(ecken * {'voll': 1, 'pc': 0.85, 'q': 0.62, 'pcf': 0.55, 'qf': 0.42}.get(a, 1))))
    try: return klotz(halb, seed, ecken, c, c2, fase, hell=k.pop('hell', 0.40), **k)
    finally: S.art, S.q, TEIL[0] = a, q, t


@contextlib.contextmanager
def grob(**k):
    """Teil in einer gröberen Stufe bauen: grob(voll='q', pc='pcm', q='qf')."""
    a, q = S.art, S.q; n = k.get(a)
    if n: S.art = n; S.q = STUFEN[n][0]
    try: yield
    finally: S.art, S.q = a, q


def drehen(n):
    n = norm(np.asarray(n, float)); u = np.array([0, 1.0, 0]) if abs(n[1]) < 0.9 else np.array([1.0, 0, 0]); x = norm(np.cross(u, n)); return np.stack([x, np.cross(n, x), n], 1)
def laengs(p, q):
    """Drehmatrix: x-Achse von p nach q."""
    x = norm(np.asarray(q, float) - np.asarray(p, float)); u = np.array([0, 1.0, 0]) if abs(x[1]) < 0.95 else np.array([0, 0, 1.0]); z = norm(np.cross(x, u)); return np.stack([x, np.cross(z, x), z], 1)
def hoch(p, q):
    """Drehmatrix: y-Achse von p nach q."""
    y = norm(np.asarray(q, float) - np.asarray(p, float)); u = np.array([0, 0, 1.0]) if abs(y[2]) < 0.95 else np.array([1.0, 0, 0]); x = norm(np.cross(y, u)); return np.stack([x, y, np.cross(x, y)], 1)
def voll_(n): return n / max(S.q, 1e-6)      # Eckenzahl, die S.q nicht verkleinert


def bolzen(L, r=0.016, c=EIS3, form='rund'):
    """Bolzen- und Nietköpfe [(Ort, Richtung), ...]; auf der Quest und in der Ferne entfallen sie."""
    if S.art not in ('voll', 'pc'): return M()
    if form == 'rund': m = dreh([(0, r * 0.62), (r * 0.62, r * 0.50), (r, 0.0)], voll_(je(voll=12, pc=6)), 'metall', c, 0.8, hart=180 if S.art == 'voll' else 60)
    else:   # Sechskant mit Scheibe
        m = dreh([(0, r * 0.62), (r * 0.80, r * 0.60), (r * 0.86, r * 0.50), (r * 0.86, 0)], voll_(6), 'eisen', c, 0.5, hart=20)
        if S.art == 'voll': m = m + dreh([(r * 0.7, r * 0.12), (r * 1.25, r * 0.12), (r * 1.32, 0)], voll_(16), 'eisen', c, 0.5, hart=30)
    m = m.r(90, 0, 0); return sum((m.mat(drehen(n)).t(*p) for p, n in L), M())


def kante(p, q, b=0.18, d=0.18, c=HOLZ, n=(0, 0, 1), f=0.016, stoff='eiche', krumm=0.0, **k):
    """Behauener Balken mit der Achse von p nach q (Breite b quer zu n, Tiefe d entlang n)."""
    m = balken(p, q, b, d, c, n, f, stoff, krumm, fein=True, **k).t(*(-norm(np.asarray(n, float)) * d / 2))
    if stoff in ('eiche', 'altholz') and S.art in ('voll', 'pc', 'q'):   # abgewetzte Kanten, Kohlestaub an den Stößen
        p, q, v = (np.asarray(w, float) for w in (p, q, n)); L = np.linalg.norm(q - p); x = (q - p) / L; v = v if abs(norm(v) @ x) < 0.98 else np.array([0, 0, 1.0]) if abs(x[2]) < 0.9 else np.array([1.0, 0, 0]); v = norm(v - x * (v @ x)); y = np.cross(v, x)
        ab = np.minimum(np.abs(m.N @ y), np.abs(m.N @ v)) * 1.414; t = (m.P - p) @ x; rand = np.exp(-np.clip(np.minimum(t, L - t), 0, None) / 0.10); m.C = np.clip(m.C * ((1 + 0.42 * ab) * (1 - 0.30 * rand))[:, None], 0, 1.25)
    return m


def stempel(p, q, r0=0.10, r1=None, c=HOLZ, seed=1, krumm=0.012, stoff='eiche', risse=2, rinde=0.35, splitter=(0, 0), n=None, seg=None, rc='#4a3022'):
    """Rundholz: unrunder Querschnitt, leicht krumm, Trockenrisse, Rindenreste, Hirnholz mit Jahresringen. splitter = (Anfang, Ende) gebrochen und ausgefranst."""
    g = np.random.default_rng(seed); p, q = np.asarray(p, float), np.asarray(q, float); L = np.linalg.norm(q - p); r1 = r0 * 0.92 if r1 is None else r1; nw = n or je(voll=26, pc=10, q=7, pcf=5, qf=4); rep = max(1, min(nw // 4, round(TAU * r0 / (2 * STREIFEN[stoff][3])))); nw = 2 * rep * int(np.ceil(nw / (2 * rep))); ns = seg or je(voll=max(8, int(L / 0.055)), pc=max(2, int(L / 0.45)), q=max(1, int(L / 1.1)), pcf=1, qf=1); fein = S.art == 'voll'
    # Seitenzahl als Vielfaches der gespiegelten Bildstreifen, sonst liegt eine Kante neben der Spiegelachse und die Maserung verschmiert dort
    th = np.linspace(0, TAU, nw + 1); t = np.linspace(0, 1, ns + 1); T, A = np.meshgrid(t, th, indexing='ij'); R = r0 + (r1 - r0) * T; form = sum(g.uniform(-0.035, 0.035) * np.cos(k * A + g.uniform(0, TAU)) for k in (2, 3, 4)); C = np.ones(T.shape); X = T * L
    if fein:
        o = g.uniform(0, 9, 3); Q = np.stack([np.cos(A).ravel(), np.sin(A).ravel(), (X * 2.2).ravel()], 1) + o; form = form + 0.022 * rauschen(Q, 2.2, seed, 3).reshape(T.shape); ri = np.clip((rauschen(Q * [1, 1, 0.5], 2.4, seed + 5, 2).reshape(T.shape) - 0.62 + 0.55 * rinde) * 5, 0, 1); ri[:, -1] = ri[:, 0]; form = form + ri * 0.045
        for _ in range(risse): a0, l0, l1, br = g.uniform(0, TAU), g.uniform(-0.1, 0.5), g.uniform(0.5, 1.1), g.uniform(0.05, 0.09); da = np.abs((A - a0 - 0.12 * np.sin(X * 5) + np.pi) % TAU - np.pi); k = np.exp(-(da / br) ** 2) * np.clip((T - l0) * 9, 0, 1) * np.clip((l1 - T) * 9, 0, 1); form = form - 0.17 * k; C = C * (1 - 0.62 * k)
        C = C * (1 - 0.0 * ri)
    form[:, -1] = form[:, 0]
    if splitter[0] or splitter[1]:   # Bruchenden: jede Faser verschieden lang
        z = g.uniform(0.0, 1.0, nw + 1) ** 1.5; z[-1] = z[0]
        for e, s in ((0, splitter[0]), (-1, splitter[1])):
            if s: X[e] += (z - 0.5) * s * (1 if e else -1); form[e] = form[e] * 1.0 - 0.10
    cy = krumm * np.sin(T * np.pi) * np.array(1.0); R = R * (1 + form); P = np.stack([X, cy + np.cos(A) * R, np.sin(A) * R], -1); F = bau._gitter(ns + 1, nw + 1); u0 = g.uniform(0, 1)
    m = M(P.reshape(-1, 3), np.zeros((P.size // 3, 3)), uv(stoff, X, A / TAU * rep * 2 * STREIFEN[stoff][3], u0).reshape(-1, 2), None, None, F); m.N = _glattrohr(P, F)
    if (np.cross(m.P[F[:, 1]] - m.P[F[:, 0]], m.P[F[:, 2]] - m.P[F[:, 0]]) * m.N[F].sum(1)).sum() < 0: m.F = F[:, ::-1].copy()   # Flächen nach außen, sonst ist die Einzeldatei von außen durchsichtig
    col = lin(c) * np.ones((P.size // 3, 3)) * C.reshape(-1, 1) * g.uniform(0.92, 1.08)
    col = col * (1 - 0.28 * np.exp(-np.minimum(T, 1 - T) * L / 0.10)).reshape(-1, 1)   # Kohlestaub an den Stößen
    if fein: w = ri.reshape(-1, 1); col = col * (1 - w) + lin(rc) * w
    m.C = col; out = m
    for e, s, sg in ((0, splitter[0], -1), (-1, splitter[1], 1)):
        ring = je(voll=[1, 0.96, 0.84, 0.7, 0.56, 0.42, 0.28, 0.14], pc=[1, 0.55], q=[1], pcf=[1], qf=[1]); z = P[e]; m0 = z[:-1].mean(0); hell = lin(BLASS) * lin(c) ** 0.4; V, CC = [], []
        for i, k in enumerate(ring): V.append(m0 + (z - m0) * k + (np.outer(sg * s * 0.45 * (1 - k) * g.uniform(-0.2, 1.0, nw + 1), [1, 0, 0]) if s else 0)); CC.append(np.repeat((hell * (0.60 if i == 0 else 1.0 if i % 2 else 0.74))[None], nw + 1, 0))
        V.append(np.repeat((m0 + ([-sg * s * 0.2, 0, 0] if s else 0))[None], nw + 1, 0)); CC.append(np.repeat((hell * 0.7)[None], nw + 1, 0)); V, CC = np.array(V), np.array(CC); F = bau._gitter(len(V), nw + 1); W = V.reshape(-1, 3); k = M(W, np.tile([sg, 0, 0.0], (len(W), 1)), uv('eiche', W[:, 1] * 0.35, W[:, 2] + 0.2, u0), CC.reshape(-1, 3), None, F)
        fn = np.cross(W[F[:, 1]] - W[F[:, 0]], W[F[:, 2]] - W[F[:, 0]]); k.F = np.where((fn[:, :1] * sg < 0), F[:, ::-1], F); l = np.linalg.norm(fn, axis=1) > 1e-12; k.F = k.F[l]; k.K = k.K[l]; k.N = normalen(W, k.F) if s else k.N; out = out + k
    return out.mat(laengs(p, q)).t(*p)


def _glattrohr(P, F):
    V = P.reshape(-1, 3); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N = np.zeros_like(V)
    for k in range(3): np.add.at(N, F[:, k], fn)
    N = N.reshape(P.shape); s = N[:, 0] + N[:, -1]; N[:, 0] = s; N[:, -1] = s; N = norm(N); m = P.mean(1, keepdims=True); N = np.where((((P - m) * N).sum(-1).mean() < 0), -N, N); return N.reshape(-1, 3)


def beschlag(p, q, b, d, breite=0.05, c=EIS, dick=0.008, niet=True, stoff='eisen', n=(0, 0, 1)):
    """Eisenband um einen Balken: Mitte p, Balkenachse Richtung q, Balkenmaße b (quer zu n) und d (entlang n)."""
    p, q, n = (np.asarray(v, float) for v in (p, q, n)); x = norm(q); n = norm(n - x * (n @ x)); y = np.cross(n, x); m = quader(breite, b + 2 * dick, d + 2 * dick, stoff, min(0.004, dick * 0.6) if S.art == 'voll' else 0, 1, c, g=0.35, kante=0.5, tl=0.12)
    if niet: m = m + bolzen([((0, s * b * 0.27, e * (d / 2 + dick)), (0, 0, e)) for s in (-1, 1) for e in (-1, 1)] + ([((0, e * (b / 2 + dick), 0), (0, e, 0)) for e in (-1, 1)] if S.art == 'voll' else []), min(0.015, breite * 0.27), EIS3)
    return m.mat(np.stack([x, y, n], 1)).t(*p)


def seil(pts, r=0.012, c='#d8b888', n=None, geschlossen=False, glatt=False):
    """Hanfseil: in der Einzeldatei drei gedrehte Litzen, sonst Rundstrang mit Seiltextur."""
    A = np.asarray(pts, float); L = np.linalg.norm(np.diff(A, axis=0), axis=1).sum()
    if S.art == 'voll' and not glatt:
        a = np.linspace(0, TAU, 19)[:-1]; k = 1 + 0.16 * np.cos(3 * a); Q = np.stack([np.cos(a) * k, np.sin(a) * k], 1); seg = max(4, int(L / (r * 1.1))); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]; t = np.linspace(0, s[-1], min(seg, 900)); B = np.stack([np.interp(t, s, A[:, i]) for i in range(3)], 1); return rohr(B, r, 6, 'seil', c, quer=Q, dreh_=L / (r * 9), geschlossen=geschlossen)
    return rohr(A, r, voll_(n or je(voll=9, pc=6, q=4, pcf=3, qf=3)), 'seil', c, geschlossen=geschlossen, zu=False, dreh_=L / (r * 26) if S.art == 'pc' and glatt is False and len(A) > 30 else 0)


def windung(r, y0, y1, w, rs=0.018, c='#e0c090', achse='y', seed=1):
    """Seilwicklung um eine Trommel: w Windungen, Halbmesser r."""
    n = je(voll=26, pc=11, q=7, pcf=6, qf=5); t = np.linspace(0, 1, int(n * w) + 1); g = np.random.default_rng(seed); A = np.stack([np.cos(t * w * TAU) * r, y0 + (y1 - y0) * t, np.sin(t * w * TAU) * r], 1); return rohr(A, rs, voll_(je(voll=8, pc=5, q=3, pcf=3, qf=3)), 'seil', c, zu=True)


def glied(l=0.10, b=0.062, r=0.011, c=EIS3):
    """Kettenglied, Mitte im Ursprung, Länge entlang y, Breite entlang x."""
    k = je(voll=26, pc=10, q=8, pcf=6, qf=6); a = np.linspace(0, TAU, k + 1); h = (l - b) / 2; P = np.stack([np.cos(a) * (b / 2 - r), np.sin(a) * (b / 2 - r) + np.sign(np.round(np.sin(a), 6)) * h, 0 * a], 1); return rohr(P, r, voll_(je(voll=9, pc=5, q=4, pcf=3, qf=3)), 'eisen', c, 0.5, geschlossen=True)


def kette(y0, y1, l=0.10, b=0.062, r=0.011, c=EIS3, seed=1):
    """Hängende Kette aus einzelnen Gliedern entlang y."""
    schritt = l - 2.1 * r; n = max(2, int(round(abs(y1 - y0) / schritt))); m = glied(l, b, r, c); g = np.random.default_rng(seed); return sum((m.r(0, 90 * (i % 2) + g.uniform(-9, 9), g.uniform(-3, 3)).t(0, y0 + (y1 - y0) * (i + 0.5) / n, 0) for i in range(n)), M())


def brocken_(halb, seed, ecken=8, c=KOHLE, c2=None, stoff='kohle', **k):
    """Kleiner Brocken (Kohle, Schotter): kantig, sparsam."""
    ecken = je(voll=ecken, pc=min(ecken, 6), q=min(ecken, 4), pcf=3, qf=2)
    gl = k.pop('glanz_', 0.5 if stoff in ('kohle', 'metall') else 0.0)
    with grob(voll='q', pc='pcf', q='qf', pcf='qf'): m = klotz(halb, seed, ecken, c, c2, k.pop('fase', 0.10), k.pop('schief', 0.5), k.pop('schnitt', (0.62, 0.95)), 0.0, stoff, bahn=max(0.06, float(np.mean(halb)) * je(voll=1.1, pc=1.5, q=2.2)), hell=k.pop('hell', 0.6), tief=-2, **k)
    m.G = np.full(len(m.P), gl); return m


def haufen(n, breite, tiefe, hoehe, gr=(0.05, 0.13), seed=1, farben=(KOHLE, '#4a485a', '#6c6a80'), kern=True, stoff='kohle', form=None):
    """Schütthaufen aus einzelnen Brocken über einem dunklen Kern; n = Brocken in der Einzeldatei."""
    g = np.random.default_rng(seed); z = max(5, int(n * je(voll=1, pc=0.40, q=0.17, pcf=0.15, qf=0.10))); gf = (n / z) ** 0.36; out = M(); f = form or (lambda d: np.clip(1 - d, 0, 1) ** 0.85)
    if kern: k = je(voll=22, pc=10, q=7, pcf=6, qf=5); th = np.linspace(0, TAU, k + 1); rr = np.linspace(1, 0, je(voll=9, pc=5, q=3, pcf=3, qf=3)); R, A = np.meshgrid(rr, th, indexing='ij'); X, Z = np.cos(A) * R * breite, np.sin(A) * R * tiefe; Y = f(R) * hoehe * 0.86; Y[0] = -0.03; P = np.stack([X, Y, Z], -1); F = bau._gitter(len(rr), k + 1); V = P.reshape(-1, 3); m = M(V, normalen(V, F), uv(stoff, V[:, 0], V[:, 2] + 3), None, None, F).f(farben[1]); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); m.F = F[:, ::-1] if fn[:, 1].sum() < 0 else F; m.N = normalen(V, m.F); m.C = m.C * 0.7; out = out + m
    for i in range(z):
        d = np.sqrt((i + 0.5) / z); a = i * 2.39996 + g.uniform(-0.3, 0.3); s = g.uniform(*gr) * gf * (1.0 + 0.25 * (1 - d)); ein = (gf - 1) * gr[1] * 0.85; x, zz = np.cos(a) * d * (breite * 0.97 - ein), np.sin(a) * d * (tiefe * 0.97 - ein); h = np.array([1, g.uniform(0.6, 0.95), g.uniform(0.7, 1.1)]) * s
        out = out + brocken_(h, seed * 100 + i, int(g.integers(5, 9)), farben[int(g.integers(len(farben)))], stoff=stoff).r(g.uniform(-40, 40), g.uniform(0, 360), g.uniform(-40, 40)).t(x, f(d) * hoehe * 0.9 + s * 0.12 - ein * 0.6, zz)
    return out


def stab(r, h, seed=1, mat='aqua', c=(AQT, AQ, AQ2), n=6, spitz=0.30, fuss=0.75):
    """Kristallstab vom Ursprung nach oben: ungleiche Prismenflächen, schiefe Spitze, helle Kanten, Verlauf von dunkel nach hell."""
    g = np.random.default_rng(seed); a = np.arange(n) * TAU / n + g.uniform(-0.20, 0.20, n) + g.uniform(0, TAU); rr = r * g.uniform(0.86, 1.10, n); R = np.stack([np.cos(a) * rr, np.sin(a) * rr], 1); top = h * (1 - spitz * g.uniform(0.7, 1.3, n)); sp = np.array([g.uniform(-0.30, 0.30) * r, h, g.uniform(-0.30, 0.30) * r]); fein = S.art == 'voll'; out = M(); lagen = je(voll=5, pc=2, q=1); P, N, U, C, F = [], [], [], [], []
    def flach(Q, cc, u=None):   # ebenes Vieleck mit heller Randlinie
        Q = np.array(Q, float); no = np.cross(Q[1] - Q[0], Q[2] - Q[0]); no = norm(no[None])[0]; mi = Q.mean(0); no = -no if no @ (mi - [0, mi[1], 0]) < -1e-9 or (abs(no @ (mi - [0, mi[1], 0])) < 1e-9 and no[1] < 0) else no; k = len(Q); t = norm(np.cross(no, [0, 1, 0.001])[None])[0]; b = np.cross(t, no); b = b if b[1] > 0 else -b; vt = Q @ t; br = max(1e-4, np.ptp(vt)); sk = min(1.0, STREIFEN['kristall'][3] / br * 0.97); u1 = u0 + g.uniform(0, 1); uvs = lambda V: uv('kristall', V @ b, V @ t - vt.min(), u1, sk); j = sum(len(x) for x in P); hell = 0.80 + 0.30 * np.clip(no @ np.array([0.35, 0.75, 0.55]) * 0.5 + 0.5, 0, 1) + g.uniform(-0.09, 0.09)
        if fein or S.art == 'pc':
            I = mi + (Q - mi) * (1 - min(0.16, 0.10 if fein else 0.12)); V = np.concatenate([Q, I]); w = np.r_[np.full(k, 1.0), np.zeros(k)]; tri = [(i, (i + 1) % k, k + (i + 1) % k) for i in range(k)] + [(i, k + (i + 1) % k, k + i) for i in range(k)] + [(k, k + i, k + i + 1) for i in range(1, k - 1)]
        else: V = Q; w = np.full(k, 0.3); tri = [(0, i, i + 1) for i in range(1, k - 1)]
        f = np.array(tri); fn = np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]]) @ no; f = np.where(fn[:, None] < 0, f[:, ::-1], f); y = np.clip(V[:, 1] / h, 0, 1); cc_ = rampe(list(c), y ** 0.85) * hell; cc_ = cc_ + (np.clip(cc_ * 1.6 + 0.10, 0, 1) - cc_) * (w * 0.55)[:, None]; P.append(V); N.append(np.tile(no, (len(V), 1))); U.append(uvs(V)); C.append(cc_); F.append(f + j)
    u0 = g.uniform(0, 5)
    for i in range(n):
        j = (i + 1) % n; p0, p1 = R[i], R[j]; H0, H1 = top[i], top[j]; ys = np.linspace(0, 1, lagen + 1)
        for l in range(lagen): Y0, Y1 = ys[l], ys[l + 1]; s0, s1 = fuss + (1 - fuss) * Y0, fuss + (1 - fuss) * Y1; flach([(p0[0] * s0, H0 * Y0, p0[1] * s0), (p1[0] * s0, H1 * Y0, p1[1] * s0), (p1[0] * s1, H1 * Y1, p1[1] * s1), (p0[0] * s1, H0 * Y1, p0[1] * s1)], None) if not (fein or S.art == 'pc') or lagen == 1 else None
        if (fein or S.art == 'pc') and lagen > 1: flach([(p0[0] * fuss, 0, p0[1] * fuss), (p1[0] * fuss, 0, p1[1] * fuss), (p1[0], H1, p1[1]), (p0[0], H0, p0[1])], None)
        flach([(p0[0], H0, p0[1]), (p1[0], H1, p1[1]), tuple(sp)], None)
    return M(np.concatenate(P), np.concatenate(N), np.concatenate(U), np.clip(np.concatenate(C), 0, 1), None, np.concatenate(F)).stoff(mat)


def druse(stoepsel, seed=1, mat='aqua', c=(AQT, AQ, AQ2), **k):
    """Mehrere Stäbe: [(x, y, z, Halbmesser, Höhe, Neigung in Grad, Richtung in Grad), ...]"""
    out = M()
    for i, (x, y, z, r, h, ne, ri) in enumerate(stoepsel): out = out + stab(r, h, seed * 50 + i, mat, c, **k).r(ne, 0, 0).r(0, ri, 0).t(x, y, z)
    return out


def tropfstein(r, h, seed=1, c=('#5e5248', '#9c8a74', '#d6c6a8'), ab=1, wulst=0.10):
    """Tropfstein mit Sinterwülsten und Rinnen vom Ursprung aus: ab=1 nach oben (Stalagmit), -1 nach unten (Stalaktit)."""
    g = np.random.default_rng(seed); nw = je(voll=30, pc=12, q=7, pcf=6, qf=5); ns = je(voll=40, pc=13, q=6, pcf=4, qf=3); th = np.linspace(0, TAU, nw + 1); t = np.linspace(0, 1, ns + 1); T, A = np.meshgrid(t, th, indexing='ij'); pr = (1 - T ** 2.4) ** 0.62 * (0.60 + 0.40 * (1 - T) ** 2.6) if ab > 0 else (1 - T) ** 0.55 * (0.42 + 0.58 * (1 - T) ** 2.0); k1, k2 = g.uniform(0, TAU, 2); m_ = int(g.integers(5, 8)); w = np.zeros_like(T)
    if S.art in ('voll', 'pc', 'q'): w = wulst * (0.5 + 0.5 * np.sin((T * 1.0) ** 0.8 * TAU * (h * 7) + 1.2 * np.sin(A * 2 + k1) + 0.6 * np.sin(A * 5 + k2))) ** 3 * 1.25; w = w + (0.07 * np.sin(A * m_ + k2 + T * 1.5) + 0.03 * np.sin(A * (2 * m_ + 1) + k1)) * (1 - T)
    R = r * (pr + w * (pr + 0.10) + 0.012); R[-1] = 0; krx, krz = g.uniform(-0.07, 0.07, 2) * h; P = np.stack([np.cos(A) * R + krx * T ** 2, T * h * ab, np.sin(A) * R + krz * T ** 2], -1); P[:, -1] = P[:, 0]; F = bau._gitter(ns + 1, nw + 1); V = P.reshape(-1, 3); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); ok = np.linalg.norm(fn, axis=1) > 1e-12; aus = V[F].mean(1) - np.array([0, h * ab / 2, 0]) * [0, 1, 0]; F = F if (fn * (aus * [1, 0, 1]))[ok].sum() > 0 else F[:, ::-1]; F = F[ok]
    N = np.zeros_like(V); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    for q in range(3): np.add.at(N, F[:, q], fn)
    N = N.reshape(P.shape); s = N[:, 0] + N[:, -1]; N[:, 0] = s; N[:, -1] = s; N[-1] = [0, ab, 0]; N = norm(N).reshape(-1, 3); rep = max(1, min(nw // 4, round(TAU * r * 0.8 / (2 * STREIFEN['stein'][3])))); m = M(V, N, uv('stein', T * h, A / TAU * rep * 2 * STREIFEN['stein'][3], g.uniform(0, 1)).reshape(-1, 2), None, None, F); m.C = np.clip(rampe(list(c), (T ** 1.15).ravel()) * (1 + 1.6 * (w.ravel() - w.mean()))[:, None] * g.uniform(0.92, 1.08), 0, 1); return m


def rad(r, b, speichen=6, seed=1, c=EIS, nabe=0.28, kranz=0.16, spur=None, achse='x', messing=MESSING):
    """Gussrad mit Speichen, Achse entlang x, Mitte im Ursprung; spur = Halbmesser des Spurkranzes (Seite +x)."""
    n = je(voll=44, pc=16, q=10, pcf=8, qf=7); k = r * (1 - kranz); prof = [(k, -b / 2), (r, -b / 2 + 0.004), (r, b / 2 - 0.004), (k, b / 2)] if not spur else [(k, -b / 2), (r, -b / 2 + 0.004), (r, b * 0.22), (spur, b * 0.30), (spur, b / 2 - 0.003), (k, b / 2)]; prof = prof + [(k, -b / 2)]; m = dreh(prof, voll_(n), 'eisen', c, 0.45, hart=30, laengs=False)
    if fern(): return (m + dreh([(0, b * 0.2), (k, b * 0.2)], voll_(n), 'eisen', EIS2, laengs=False) + dreh([(k, -b * 0.2), (0, -b * 0.2)], voll_(n), 'eisen', EIS2, laengs=False)).r(0, 0, -90)
    for i in range(speichen):
        a = i * TAU / speichen; q = quader(k - r * nabe * 0.8, b * 0.42, r * 0.17, 'eisen', 0.005 if S.art == 'voll' else 0, 0, c, g=0.4).t((k + r * nabe * 0.8) / 2, 0, 0); m = m + q.r(0, np.degrees(a), 0)
    m = m + dreh([(0, -b * 0.62), (r * nabe, -b * 0.62), (r * nabe, b * 0.55), (r * nabe * 0.7, b * 0.72), (0, b * 0.72)], voll_(je(voll=24, pc=10, q=7)), 'metall', messing, 0.8, hart=30, laengs=False); return m.r(0, 0, -90)


def tafel(w, h, d, c='#2c3040', rahmen=MESSING, raute=0.055):
    """Dunkle Eisentafel mit Messingraute (Zeichen der Grube), Vorderseite +z, Rückseite bei 0."""
    m = quader(w, h, d, 'eisen', 0.005, 0, c, g=0.3).t(0, 0, d / 2)
    if fern(): return m
    o, i = raute2d(raute * 0.72, raute), raute2d(raute * 0.46, raute * 0.68)
    for k in range(4): m = m + platte(np.array([o[k], o[(k + 1) % 4], i[(k + 1) % 4], i[k]]), 0.007, 0.0015 if S.art == 'voll' else 0, 'metall', rahmen, 0.9, unten=False).t(0, 0, d)
    return m + bolzen([((x * (w / 2 - 0.018), y * (h / 2 - 0.018), d), (0, 0, 1)) for x in (-1, 1) for y in (-1, 1)], 0.009, rahmen)


def funken(a, P, mat='aqua', c=AQ2, gr=0.012, h=0.35, cyc=2, seed=1):
    """Schwebende Glimmpunkte (kleine Rauten)."""
    g = np.random.default_rng(seed); z = je(voll=len(P), pc=min(len(P), 4), q=min(len(P), 2), pcf=0, qf=0)
    for i, p in enumerate(P[:z]): s = gr * g.uniform(0.7, 1.3); a.teil(bau.kristall(s, s * 3.2, 4, mat, c, 0.3).t(*p), p, funkelt(h, cyc + i % 3, ph=float(g.uniform(0, 1))))

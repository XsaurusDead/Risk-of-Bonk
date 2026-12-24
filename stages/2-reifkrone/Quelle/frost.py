"""Winterformen der Reifkrone: Schneehauben, Eiszapfen, Schneeflocken, behauene Steinhaut (gerade oder um Türme gebogen),
Spitzbogenfenster, Kegeldächer mit Schnee, verschneite Nadelbäume. Baut auf dem Formenbaukasten und der Werkstatt auf."""
from teile import *
from natur import *
from gestein import *
from dach import ziegeldach, kanten, SCHEIBE, balken, kantholz, scheibe, firstziegel
import bau

SCHNEE = ['#9fc0ea', '#cfe2f8', '#f2f8ff', '#ffffff']                       # Schatten … Kuppe
STEIN = ('#a9bedb', '#b9cbe4', '#9bb1d2', '#c8d7ec', '#8fa7cb')             # behauener Eisstein
DUNKEL_ST = ('#5f7cae', '#6b88b8', '#54719f', '#7894c2')                    # Sockel und Pfeiler
NAVY, NAVY2, FUGE = '#2c4a86', '#3d62a6', '#4a6290'
DACH = ('#2f58a8', '#3a68bc', '#274b94', '#4a7acc', '#21427f')
EISB = ['#3f9fd0', '#7fcdec', '#c4f0fc', '#ffffff']                         # Eis: Tiefe … Kante
FELS, FELS2, FELS3 = ('#8c9ebe', '#6f83a8'), ('#7e93b8', '#5f759c'), ('#9aabc6', '#7d8fb2')
HOLZ, HOLZ_D, HOLZ_H = '#c89a78', '#94705c', '#ecc8a4'
CYAN = '#8ff6ff'
KG = [(-1, -0.12), (-1.02, 0.22), (-0.72, 0.70), (-0.26, 0.97), (0.26, 0.97), (0.72, 0.70), (1.02, 0.22), (1, -0.12)]
KP = [(-1, -0.12), (-0.86, 0.55), (0, 1.0), (0.86, 0.55), (1, -0.12)]
KQ = [(-1, -0.12), (0, 1.0), (1, -0.12)]


def schneeton(m, tief=0.0):
    """Schnee einfärben: Kuppen weiß, Flanken und Unterkanten blau."""
    m.C = np.clip(rampe(SCHNEE, 0.40 + 0.62 * np.clip(m.N[:, 1], -0.6, 1) + 0.10 * rauschen(m.P, 3.0, 5, 2) - tief) * (m.C if m.C.max() > 1.01 else 1), 0, 1); return m


def _netz(P, nu, nv, stoff='schnee', LU=1.0, LV=1.0, skal=None, zu=False):
    """Punktgitter (nu, nv, 3) als Netz mit weichen Normalen; zu = u läuft ringsum."""
    F = bau._gitter(nu, nv); Q = P.reshape(-1, 3); N = normalen(Q, F); u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij'); HV = STREIFEN[stoff][3]; feld = LV / max(1, nv - 1); skal = skal or min(1.0, HV / max(1e-6, feld)); k = max(1, round(LU / STREIFEN[stoff][2] * skal)) * STREIFEN[stoff][2] / skal if zu else LU
    return M(Q, N, uv(stoff, (u * k).ravel(), (v * LV).ravel(), zuf(), skal), None, None, F)


def nach_oben(m):
    """Umlaufsinn so drehen, dass die Fläche im Mittel nach oben oder außen zeigt."""
    f = np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]])
    if f[:, 1].sum() < 0: m.F = m.F[:, ::-1]; m.N = -m.N
    return m


# ------------------------------------------------------------------ Schnee
def decke(w, t, d=0.08, seed=1, ueb=0.03, lappen=0.05, nx=14, nz=8, wild=0.30, mat='atlas'):
    """Schneedecke auf einem Rechteck w × t (Oberkante y = 0): dicke, runde Haube, die in weichen Lappen über die Kante hängt."""
    g = np.random.default_rng(seed); s = je(voll=1, pc=0.55, q=0.32, pcf=0.2, qf=0.15); nx, nz = max(3, int(round(nx * s)) | 1), max(3, int(round(nz * s)) | 1); a = lambda n: np.sin(np.linspace(-1, 1, n + 1) * np.pi / 2) * 0.55 + np.linspace(-1, 1, n + 1) * 0.45; u, v = np.meshgrid(a(nx), a(nz), indexing='ij'); ph = g.uniform(0, 50, 3)
    x, z = u * (w / 2 + ueb), v * (t / 2 + ueb); n1 = rauschen(np.stack([x, z * 0, z], -1).reshape(-1, 3) + ph, 3.2 / max(0.35, min(w, t) ** 0.5), seed, 2).reshape(u.shape); e = (np.clip(1 - np.abs(u) ** 5, 0, 1) * np.clip(1 - np.abs(v) ** 5, 0, 1)) ** 0.42; y = d * e * (1 + wild * n1); rand = np.maximum(np.abs(u), np.abs(v)) > 0.999
    lp = 0.5 + 0.5 * np.sin((x * 1.0 + z * 1.3) * 7.0 / max(0.3, min(1.2, w)) + ph[0]) * np.cos((x - z) * 11.0 / max(0.3, min(1.2, w)) + ph[1]); y = np.where(rand, -lappen * (0.25 + 0.95 * lp), y); ein = np.where(rand, 1 - 0.35 * ueb / max(0.05, min(w, t)), 1); m = _netz(np.stack([x * ein, y, z * ein], -1), nx + 1, nz + 1, 'schnee', w, t); return schneeton(nach_oben(m)).stoff(mat)


def rundhaube(r, d=0.1, seed=1, ueb=0.03, lappen=0.06, n=26, k=6, spitz=0.0, wild=0.22, mat='atlas', e=1.0, oval=1.0):
    """Runde Schneehaube (Oberkante der Unterlage y = 0); spitz = zusätzliche Höhe in der Mitte."""
    g = np.random.default_rng(seed); n = max(6, je(voll=n, pc=int(n * 0.5), q=int(n * 0.32), pcf=6, qf=5)); k = je(voll=k, pc=max(3, k // 2), q=2, pcf=2, qf=1); th = np.linspace(0, TAU, n + 1); ph = g.uniform(0, TAU, 4); w = 0.5 + 0.28 * np.sin(3 * th + ph[0]) + 0.22 * np.sin(5 * th + ph[1])
    R = [np.c_[np.full(n + 1, r + 0.5 * ueb), -lappen * (0.2 + 1.0 * w)], np.c_[(r + ueb) * (1 + 0.03 * np.sin(4 * th + ph[2])), d * (0.22 + 0.10 * np.sin(4 * th + ph[3]))]]
    for q in np.linspace(0.86, 0, k + 1)[:-1]: R.append(np.c_[np.full(n + 1, r * q), (d * (1 - q ** 3.2) ** 0.6 * 0.97 + 0.03 * d + spitz * (1 - q) ** e) * (1 + wild * 0.5 * np.sin(2 * th + ph[1] + 3 * q) * q)])
    R.append(np.c_[np.zeros(n + 1), np.full(n + 1, d + spitz)]); R = np.array(R); P = np.stack([np.cos(th)[None] * R[..., 0], R[..., 1], np.sin(th)[None] * R[..., 0] * oval], -1).transpose(1, 0, 2); m = _netz(P, n + 1, len(R), 'schnee', TAU * r, 1.2 * r, zu=True)
    f = np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]]); ok = np.linalg.norm(f, axis=1) > 1e-12; m.F, m.K = m.F[ok], m.K[ok]; return schneeton(nach_oben(m)).stoff(mat)


def schneelauf(pfad, br=0.05, h=None, seed=1, seg=5, wild=0.25, enden=0.35, mat='atlas', quer=None):
    """Schnee auf einem Balken, Ast oder Bogen: folgt dem Pfad (Oberkante), halbe Breite br, Höhe h."""
    g = np.random.default_rng(seed); A = np.asarray(pfad, float); h = h or br * 0.8; L = np.linalg.norm(np.diff(A, axis=0), axis=1).sum()
    if len(A) == 2: k = max(2, je(voll=int(np.clip(L / (br * 1.5), 4, 40)), pc=int(np.clip(L / (br * 4), 2, 12)), q=2, pcf=1, qf=1)); A = A[0] + (A[1] - A[0]) * np.linspace(0, 1, k + 1)[:, None]
    else: A = spline(A, je(voll=seg, pc=max(1, seg // 2), q=1))
    ph = g.uniform(0, TAU, 3); f = max(3.0, L / max(br, 1e-3) * 0.55); R = lambda t: (1 + wild * (0.6 * np.sin(f * t + ph[0]) + 0.4 * np.sin(2.3 * f * t + ph[1]))) * min(1.0, 0.12 + min(t, 1 - t) / max(1e-3, enden * min(1, 3 * br / L)) * 0.88)
    Q = quer or je(voll=KG, pc=KP, q=KQ, pcf=KQ, qf=KQ); Q = np.array(Q, float)[::-1] * [br, h]; m = rohr(A, R, quer=Q, stoff='schnee', up=(0, 1, 0), zu=S.art == 'voll', skal=min(1.0, STREIFEN['schnee'][3] / (br * 1.2))); return schneeton(m).stoff(mat)


def schneestreu(P, r=0.05, seed=1, flach=0.5):
    """Kleine Schneehäufchen an Punkten."""
    g = np.random.default_rng(seed); return sum((rundhaube(r * g.uniform(0.7, 1.25), r * flach * g.uniform(0.8, 1.3), seed * 31 + i, 0.0, 0.01, 12, 3).t(*p) for i, p in enumerate(P)), M())


# ------------------------------------------------------------------ Eis
def eiston(m, y0=None, y1=None, um=False, kraft=1.0):
    """Eis einfärben: unten satt, nach oben und an steilen Kanten hell; um = Spitze unten (Zapfen)."""
    y = m.P[:, 1]; y0 = y.min() if y0 is None else y0; y1 = y.max() if y1 is None else y1; t = np.clip((y - y0) / max(1e-6, y1 - y0), 0, 1); t = 1 - t if um else t
    m.C = np.clip(rampe(EISB, 0.16 + 0.62 * kraft * t ** 0.8 + 0.12 * np.clip(m.N[:, 1], -1, 1) + 0.10 * np.clip(m.N[:, 2] * 0.5 + m.N[:, 0] * 0.3, -1, 1)) * m.C, 0, 1); return m


def zapfen(l=0.3, r=0.04, seed=1, n=9, krumm=0.06, mat='eis'):
    """Eiszapfen, hängt vom Ursprung nach unten: Ringwülste, leicht gebogen, Tropfen an der Spitze."""
    g = np.random.default_rng(seed); k = je(voll=9, pc=3, q=1, pcf=1, qf=1); t = np.linspace(0, 1, k + 1); w = g.uniform(0, TAU); ph = g.uniform(0, TAU); A = np.stack([np.cos(w) * krumm * l * t ** 2, -l * t, np.sin(w) * krumm * l * t ** 2], 1); welle = 0.13 if S.art == 'voll' else 0
    m = rohr(A, lambda q: r * ((1 - q) ** 0.85 * (0.72 + 0.28 * (1 - q) ** 3) * (1 + welle * np.sin(q * 26 + ph)) + 0.02), je(voll=n, pc=5, q=4, pcf=3, qf=3) / max(S.q, 1e-6), 'eis', None, zu=False, skal=0.8)
    m.C = np.clip(rampe(EISB, 0.55 + 0.42 * np.clip(-m.P[:, 1] / l, 0, 1) - 0.22 * np.exp(m.P[:, 1] / (0.12 * l))) * m.C, 0, 1); return m.stoff(mat)


def zapfenreihe(p, q, n, l=(0.08, 0.3), r=0.03, seed=1, durch=0.0, mat='eis'):
    """Zapfen entlang der Kante p–q, in Gruppen wechselnd lang; durch = Durchhang in der Mitte."""
    g = np.random.default_rng(seed); p, q = np.asarray(p, float), np.asarray(q, float); n = max(2, int(round(n * je(voll=1, pc=0.62, q=0.34, pcf=0.16, qf=0.1)))); t = (np.arange(n) + g.uniform(0.15, 0.85, n)) / n; w = 0.5 + 0.5 * np.sin(t * TAU * max(1, n / 7) + g.uniform(0, 6)); L = l[0] + (l[1] - l[0]) * np.clip(w * 0.7 + g.uniform(-0.1, 0.4, n), 0, 1); gr = je(voll=1, pc=1.1, q=1.5, pcf=2.2, qf=2.6)
    return sum((zapfen(L[i], r * gr * (0.55 + 0.6 * L[i] / l[1]) * g.uniform(0.85, 1.15), int(g.integers(1e6)), mat=mat).t(*(p + (q - p) * t[i] - [0, durch * 4 * t[i] * (1 - t[i]), 0])) for i in range(n)), M())


def eiskristall(r, h, seed=1, n=6, neig=(0, 0), mat='eis', farbe=None, schulter=0.72, fuss=0.75, fase=True, kante=0.10, spitze=0.12):
    """Gewachsener Kristall: sechsseitige Säule mit schräg geschnittener Spitze und hellen, gefasten Kanten. Fuß bei y = 0."""
    g = np.random.default_rng(seed); n = n if nah() else 4 if S.art in ('pcf', 'pcm') else 3; a = np.arange(n) * TAU / n + g.uniform(-0.16, 0.16, n) + g.uniform(0, TAU); q = r * g.uniform(0.86, 1.1, n); ex, ez = g.uniform(-0.22, 0.22, 2) * r; ys = h * schulter * (1 + g.uniform(-0.09, 0.09, n))
    U = np.stack([np.cos(a) * q * fuss, 0 * a, np.sin(a) * q * fuss], 1); O = np.stack([np.cos(a) * q, ys, np.sin(a) * q], 1); T = np.array([ex, h, ez]); K = kante if fase and S.art in ('voll', 'pc') else 0; P, N, C, F = [], [], [], []
    def viel(Q, hell):   # ebenes Vieleck, mit heller Fase
        Q = np.array(Q); c = Q.mean(0); nn = np.cross(Q[1] - Q[0], Q[2] - Q[0]); nn = nn / max(1e-12, np.linalg.norm(nn)); nn = nn if nn @ (c - [0, h * 0.4, 0]) > 0 else -nn; i0 = sum(len(p) for p in P); z = len(Q); I = c + (Q - c) * (1 - K * (1.0 if S.art == 'voll' else 0.8)) if K else Q
        if K:
            P.append(np.vstack([I + nn * r * 0.012, Q])); N.append(np.vstack([np.tile(nn, (z, 1)), norm(np.tile(nn, (z, 1)) + 0.7 * norm(Q - c))])); C.append(np.r_[np.full(z, hell), np.full(z, 1.0)]); f = [(i, (i + 1) % z, z + (i + 1) % z) for i in range(z)] + [(i, z + (i + 1) % z, z + i) for i in range(z)] + [(0, i, i + 1) for i in range(1, z - 1)]
        else: P.append(Q); N.append(np.tile(nn, (z, 1))); C.append(np.full(z, hell)); f = [(0, i, i + 1) for i in range(1, z - 1)]
        F.append(np.array(f) + i0)
    for i in range(n): j = (i + 1) % n; hell = 0.30 + 0.24 * g.random() + 0.16 * np.cos(a[i] - 1.0); viel([U[i], U[j], O[j], O[i]], hell); viel([O[i], O[j], T], hell + 0.26)
    P, N, C, F = np.concatenate(P), np.concatenate(N), np.concatenate(C), np.concatenate(F); fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); um = (fn * N[F].sum(1)).sum(1) < 0; F[um] = F[um][:, ::-1]; w = np.arctan2(P[:, 2], P[:, 0]); sk = min(1.0, STREIFEN['eis'][3] / max(1e-6, r * 1.1))
    m = M(P, N, uv('eis', P[:, 1], (w + np.pi) * r * 0.9, g.uniform(0, 1), sk), None, None, F); yy = np.clip(P[:, 1] / h, 0, 1); m.C = np.clip(rampe(farbe or EISB, C * 0.62 + 0.40 * yy ** 1.3 - 0.10 * (1 - yy) ** 3), 0, 1); m = m.stoff(mat); x, z = neig; return m.r(x, 0, z) if x or z else m


def druse(L, mat='eis', farbe=None, seed=1, **k):
    """Gruppe von Kristallen: L = [(x, z, Halbmesser, Höhe, Neigung nach außen in Grad)]."""
    out = M()
    for i, (x, z, r, h, ne) in enumerate(L): w = np.arctan2(z, x) if x or z else 0; out = out + eiskristall(r, h, seed * 37 + i, mat=mat, farbe=farbe, **k).mat(_kipp(w, ne)).t(x, 0, z)
    return out


def _kipp(w, grad): t = np.radians(grad); ax = np.array([np.sin(w), 0, -np.cos(w)]); c, s = np.cos(t), np.sin(t); x, y, z = ax; return np.array([[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s], [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s], [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]])


# ------------------------------------------------------------------ Schneeflocke und Zierrat
def flockenform(r=1.0, b=0.09, aeste=2, kern=0.2, spitz=True):
    """Umriss einer sechsarmigen Schneeflocke mit Seitenästen (gegen den Uhrzeigersinn)."""
    import shapely.geometry as sg; from shapely.ops import unary_union; T = []
    def arm(p, w, l, br): d = np.array([np.cos(w), np.sin(w)]); q = np.array([-d[1], d[0]]) * br / 2; p = np.asarray(p); e = p + d * l; return sg.Polygon([p - q, e - q * 0.8] + ([e + d * br * 0.8] if spitz else []) + [e + q * 0.8, p + q])
    for k in range(6):
        w = np.radians(90 + 60 * k); d = np.array([np.cos(w), np.sin(w)]) * r; T.append(arm((0, 0), w, r * (0.94 if spitz else 1), b * r))
        for i in range(aeste): f = 0.42 + 0.27 * i; l = r * (0.30 - 0.10 * i) if aeste > 1 else r * 0.30; T += [arm(d * f, w + s * np.radians(56), l, b * r * 0.82) for s in (-1, 1)]
    T.append(sg.Polygon([(np.cos(np.radians(60 * k)) * kern * r, np.sin(np.radians(60 * k)) * kern * r) for k in range(6)])); U = unary_union(T); return np.array(sg.polygon.orient(sg.Polygon(U.exterior)).exterior.coords)[:-1]


def flocke(r=0.2, d=0.02, c=GOLD, g=1.0, stoff='metall', mat='atlas', b=0.10, aeste=2, kern=0.2):
    """Schneeflocke als Relief (Vorderseite +z)."""
    a = aeste if nah() and S.art != 'q' else 1 if nah() else 0; m = platte(flockenform(r, b * (1 if nah() else 1.6), a, kern, S.art in ('voll', 'pc')), d, min(d * 0.35, b * r * 0.2) if S.art == 'voll' else 0, stoff, c, g, unten=False); m = m if mat == 'atlas' else m.stoff(mat)
    return m if not (S.art == 'voll' and stoff == 'metall' and mat == 'atlas') else m + kugel(r * 0.09, 12, 'metall', c, g, sy=1).s_(1, 1, 0.5).t(0, 0, d)


def raute(b=0.1, h=0.16, mat='aqua', c=CYAN, d=None): return juwel(b, h, mat, c, d or b * 0.35)
def goldband(l, h=0.05, d=0.03): return leiste(l, h, d, GOLD)
def goldring(r, y, h=0.05, d=0.03, n=36, c=GOLD): return dreh([(r - 0.01, y - h / 2), (r + d * 0.6, y - h / 2), (r + d, y - h * 0.2), (r + d, y + h * 0.2), (r + d * 0.6, y + h / 2), (r - 0.01, y + h / 2)] if S.art == 'voll' else [(r, y - h / 2), (r + d, y - h * 0.3), (r + d, y + h * 0.3), (r, y + h / 2)], n, 'metall', c, 1.0, hart=35, laengs=False)


# ------------------------------------------------------------------ behauene Steinhaut
def gerade(z=0.0, x0=0.0, y0=0.0): return lambda s, y, t: np.stack([x0 + s, y0 + y, z + t], -1)
def rund(r, y0=0.0, a0=0.0):
    """Um einen Turm gebogen: s = Bogenlänge beim Halbmesser r (Zahl oder Funktion der Höhe), Beginn bei Winkel a0 (Bogenmaß, 0 = +z, wächst nach +x)."""
    R0 = r(0) if callable(r) else r
    def f(s, y, t): w = a0 + s / R0; R = (r(y) if callable(r) else r) + t; return np.stack([np.sin(w) * R, y0 + y, np.cos(w) * R], -1)
    return f


def steinhaut(ort, L, H, reihen, feld, seed=1, farben=STEIN, frei=None, behalten=None, fuge=0.012, fase=0.028, vor=0.030, tiefe=0.05, stoff='eisstein', x0=None, umlauf=False, hinten=True, zelle=0.13, unten=None, rau=0.010, streu=0.09, versatz=0.5, moertel=FUGE, schlicht=False):
    """Mauerwerk aus einzelnen behauenen Quadern auf der Fläche ort(s, y, t): s längs 0..L (oder ab x0), y hoch 0..H, t nach außen.
    frei(s0, s1, y0, y1) -> Teilstücke (Öffnungen); behalten(s, y) -> Lücken; unten(y) = Abdunklung."""
    g = np.random.default_rng(seed); x0 = (0 if umlauf else -L / 2) if x0 is None else x0; reihen = max(1, int(round(reihen * je(voll=1, pc=1, q=1, pcm=0.6, qm=0.6, pcf=0.45, qf=0.34)))); feld = feld * je(voll=1, pc=1, q=1, pcm=1.7, qm=1.7, pcf=2.2, qf=3.0); hh = np.r_[0, np.cumsum(g.uniform(0.88, 1.12, reihen))]; hh = hh / hh[-1] * H; Q = []
    for i in range(reihen):
        z = max(1, int(round(L / feld))); b = g.uniform(0.74, 1.26, z); xs = np.r_[0, np.cumsum(b)] / b.sum() * L; o = versatz * (i % 2) * L / z + g.uniform(-0.1, 0.1) * L / z if (umlauf or z > 1) else 0
        if umlauf: S_ = [(a + o, e + o) for a, e in zip(xs[:-1], xs[1:])]
        else: X = np.unique(np.clip(np.r_[0, xs + o, xs[0:1] + o - L / z, L], 0, L)); S_ = [(a, e) for a, e in zip(X[:-1], X[1:]) if e - a > 0.04]
        for a, e in S_:
            for A, E, u, v in ([(a + x0, e + x0, hh[i], hh[i + 1])] if frei is None else frei(a + x0, e + x0, hh[i], hh[i + 1])):
                if E - A > 0.05 and v - u > 0.05 and not (behalten and not behalten((A + E) / 2, (u + v) / 2)): Q.append((A, E, u, v))
    if not Q: return M()
    HV = STREIFEN[stoff][3]; art = 'pc' if schlicht and S.art == 'voll' else S.art   # schlicht: volle Fassung mit einfachen Fasen (weit entfernte oder sehr große Flächen)
    PP, UU, CC, FF, NN, n = [], [], [], [], [], 0; Cf = np.array([lin(c) for c in farben])
    for A, E, u, v in Q:
        f0 = fuge / 2 if art in ('voll', 'pc', 'q') else 0.0; A, E, u, v = A + f0, E - f0, u + f0, v - f0; w, h = E - A, v - u; c = Cf[int(g.integers(len(Cf)))] * g.uniform(1 - streu, 1 + streu); hv = vor * g.uniform(0, 1) if nah() else vor * 0.5; f = min(fase, w * 0.3, h * 0.3); u0, sk = g.uniform(0, 1), HV / h * 0.98
        if art == 'voll':
            nx, ny = max(1, int(np.ceil((w - 2 * f) / zelle))), max(1, int(np.ceil((h - 2 * f) / zelle))); q = lambda n_, l: (np.r_[0, 0, f * 0.35, np.linspace(f, l - f, n_ + 1), l - f * 0.35, l, l], np.r_[1.0, 0.75, 0.25, np.zeros(n_ + 1), 0.25, 0.75, 1.0], np.r_[1, 0, 0, np.zeros(n_ + 1), 0, 0, 1]); (X, ex, tx), (Y, ey, ty) = q(nx, w), q(ny, h); S1, Y1 = np.meshgrid(X, Y, indexing='ij'); EX, EY = np.meshgrid(ex, ey, indexing='ij'); TX, TY = np.meshgrid(tx, ty, indexing='ij'); ein = np.maximum(EX, EY); T = np.maximum(TX, TY); W3 = np.stack([S1 + A, Y1 + u, S1 * 0], -1).reshape(-1, 3)
            nr = rauschen(W3 + u0 * 9, 5.5, 17, 2).reshape(S1.shape); ab = np.clip(rauschen(W3 + u0 * 5, 7.0, 23, 2).reshape(S1.shape) - 0.35, 0, 1); t = hv + rau * nr * (1 - ein) - f * ein * (1 + 1.4 * ab) - tiefe * T; P = ort(S1 + A, Y1 + u, t); k = S1.shape; C = c * (1 + 0.24 * np.minimum(EX + EY, 1) * (1 - T) - 0.35 * T + 0.05 * nr)[..., None]
        elif art == 'pc':
            X, Y = np.array([0, f, w - f, w]), np.array([0, f, h - f, h]); S1, Y1 = np.meshgrid(X, Y, indexing='ij'); ein = np.maximum(*np.meshgrid([1, 0, 0, 1], [1, 0, 0, 1], indexing='ij')); P = ort(S1 + A, Y1 + u, hv - (f * 0.9 + tiefe * 0.35) * ein); k = S1.shape; C = c * (1 + 0.10 * ein)[..., None] * np.ones(k + (1,))
        else: S1, Y1 = np.meshgrid([0, w], [0, h], indexing='ij'); P = ort(S1 + A, Y1 + u, S1 * 0 + hv); k = S1.shape; C = np.broadcast_to(c, k + (3,)).copy()
        F = bau._gitter(*k); P = P.reshape(-1, 3); N = normalen(P, F); s_ = N[len(N) // 2]; mi = ort(np.array([(A + E) / 2]), np.array([(u + v) / 2]), np.array([hv + 1.0]))[0] - ort(np.array([(A + E) / 2]), np.array([(u + v) / 2]), np.array([hv]))[0]
        if N.sum(0) @ mi < 0: F = F[:, ::-1]; N = -N
        PP.append(P); NN.append(N); UU.append(uv(stoff, (S1 + 0).ravel(), Y1.ravel() * 0.98 + 0.002, u0, sk)); CC.append(C.reshape(-1, 3)); FF.append(F + n); n += len(P)
    m = M(np.concatenate(PP), np.concatenate(NN), np.concatenate(UU), np.clip(np.concatenate(CC), 0, 1), None, np.concatenate(FF))
    if moertel and nah() and hinten:   # dunkler Grund, der in den Fugen sichtbar bleibt
        seg = max(1, int(np.ceil(L / je(voll=0.5, pc=0.9, q=1.2)))) if umlauf or L > 1.2 else 1; tt = -min(tiefe, 0.04) if art != 'q' else -0.012; lo = {}; bm = max(E - A for A, E, u, v in Q); ec = [ort(np.array([x]), np.array([Q[0][2]]), np.array([0.0]))[0] for x in (0.0, bm / 2, bm)]; tt -= 1.15 * np.linalg.norm(ec[1] - (ec[0] + ec[2]) / 2) if art != 'voll' else 0   # Bogenstich der breitesten Steine
        for A, E, u, v in Q: lo.setdefault((round(u, 3), round(v, 3)), []).append((A, E))
        for (u, v), z in lo.items():
            z = sorted(z); r = []
            for A, E in z:
                if r and A - r[-1][1] < 0.03: r[-1][1] = E
                else: r.append([A, E])
            for A, E in r: s_ = max(1, int(np.ceil((E - A) / (L / seg)))); X, Y = np.meshgrid(np.linspace(A, E, s_ + 1), [max(0, u - 0.004), v + 0.004], indexing='ij'); P = ort(X, Y, X * 0 + tt).reshape(-1, 3); F = bau._gitter(s_ + 1, 2); N = normalen(P, F); mi = ort(np.array([A]), np.array([u]), np.array([1.0]))[0] - ort(np.array([A]), np.array([u]), np.array([0.0]))[0]; F, N = (F[:, ::-1], -N) if N[0] @ mi < 0 else (F, N); m = m + M(P, N, uv('stein', X.ravel(), Y.ravel() * 0.2, 0.3, 0.5), np.tile(lin(moertel), (len(P), 1)), None, F)
    if unten: m.C = m.C * unten(m.P[:, 1])[:, None]
    return m


def oeffnung(x, y0, w, h, spitz=0.5):
    """Spitzbogen-Öffnung für steinhaut: Mitte x, Fuß y0, Breite w, ganze Höhe h; spitz = Anteil des Bogens. Liefert (frei, halbe Breite)."""
    hb = h * spitz
    def halb(y): t = (y - y0 - (h - hb)) / hb; return w / 2 if t <= 0 else w / 2 * np.clip(1 - t ** 1.9, 0, 1) ** 0.62 if t < 1 else 0.0
    def f(a, e, u, o):
        m = (u + o) / 2
        if m < y0 or m > y0 + h: return [(a, e, u, o)]
        b = halb(max(y0, min(m, y0 + h))) + 0.01
        if b < 0.05 or e < x - b or a > x + b: return [(a, e, u, o)]
        return [q for q in ((a, min(e, x - b), u, o), (max(a, x + b), e, u, o)) if q[1] - q[0] > 0.05]
    return f, halb


def kette_frei(*F):
    def f(a, e, u, o):
        L = [(a, e, u, o)]
        for g in F: L = [r for q in L for r in g(*q)]
        return L
    return f


def _bogenlinie(w, h, spitz=0.5, n=9, unten=True):
    """Umriss eines Spitzbogens (Fuß bei y = 0) von links unten über die Spitze nach rechts unten."""
    hb = h * spitz; t = np.linspace(0, 1, n); x = w / 2 * np.clip(1 - t ** 1.9, 0, 1) ** 0.62; y = h - hb + hb * t; L = np.c_[-x, y]; R = np.c_[x, y][::-1][1:]; P = np.vstack([L, R]); return np.vstack([[-w / 2, 0], P, [w / 2, 0]]) if unten else P


def spitzfenster(w=0.5, h=1.0, seed=1, d=0.06, bank=True, gold=True, stufe=0, schnee=True):
    """Leuchtendes Spitzbogenfenster (Fuß y = 0, Wandfläche z = 0, außen +z): Scheibe, Goldrahmen, Steg, Rautenblei, Bank mit Schnee und Zapfen."""
    n = je(voll=8, pc=5, q=3, pcf=2, qf=2); L = _bogenlinie(w, h, 0.45, n); Q = L[:, :2]; I = Q * [0.94, 0.97] + [0, 0.015 * h]; m = M(); c = np.array([0, h * 0.42]); P = np.vstack([np.r_[c, 0.012]] + [np.r_[q, 0.012] for q in I]); k = len(I); F = np.array([(0, i + 1, i) if False else (0, i, i + 1) for i in range(1, k)] + [(0, k, 1)]); F = F[:, ::-1]
    s = M(P, np.tile([0, 0, 1.0], (len(P), 1)), uv('weiss', P[:, 0], P[:, 1] * 0), np.tile(SCHEIBE, (len(P), 1)), None, F); f = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); s.F = np.where((f[:, 2] < 0)[:, None], F[:, ::-1], F); m = m + s.stoff('fenster')
    if fern(): return m
    c_ = GOLD if gold else '#6c5a50'; rq = lambda b, t: np.array([[-b, 0], [b, 0], [b, t], [-b, t]]) / 1.0; pf = np.c_[L, np.zeros(len(L))]
    if S.art == 'voll': a = pf * [1.06, 1.03, 1]; m = m + rohr(a, 1.0, quer=np.array([[-0.030, -d], [0.026, -d], [0.030, -d * 0.2], [0.012, 0.004], [-0.018, 0.004], [-0.030, -d * 0.3]]) * [w / 0.5, 1], stoff='metall', c=c_, g=1.0, up=(0, 0, -1), zu=True, runde=False)
    else: m = m + _rahmen(L, 0.075 * w if S.art == 'pc' else 0.10 * w, d, c_)
    b = 0.028 * w / 0.5
    if S.art != 'q':
        fk = 0.004 if S.art == 'voll' else 0; m = m + quader(b, h * 0.93, 0.03, 'metall', fk, 1, c_, g=0.8, bs=1, tl=0.4).t(0, h * 0.465, 0.020)
        for y in ((0.28, 0.55) if S.art == 'voll' else (0.55,)): m = m + quader(w, b * 0.8, 0.026, 'metall', fk, 0, c_, g=0.8, bs=1, tl=0.4).t(0, h * y, 0.018)
        if S.art == 'voll':
            for s1 in (-1, 1):
                for y in (0.0, 0.27, 0.54): p, q = (0, h * y + 0.02), (s1 * w * 0.48, h * (y + 0.26)); l = np.hypot(q[0], q[1] - p[1]); w_ = np.degrees(np.arctan2(q[1] - p[1], q[0])); m = m + sum(quader(l, 0.007, 0.012, 'metall', 0, 0, '#5a4a48', bs=1).r(0, 0, sg * w_ if sg > 0 else 180 - w_ if False else -w_).t(q[0] / 2, (p[1] + q[1]) / 2, 0.016) for sg in (1, -1))
    else: m = m + quader(b * 1.6, h * 0.93, 0.02, 'metall', 0, 1, c_, g=0.8).t(0, h * 0.465, 0.02)
    if bank:
        m = m + quader(w * 1.5, 0.08 * h ** 0.5, d * 2.2, 'eisstein', 0.012 if S.art == 'voll' else 0, 0, STEIN[3], tl=0.3).t(0, -0.04 * h ** 0.5, d * 0.9)
        if schnee: m = m + decke(w * 1.5, d * 2.1, 0.06, seed, 0.012, 0.035, 9, 4).t(0, 0.0, d * 0.95)
        if S.art == 'voll': m = m + zapfenreihe((-w * 0.7, -0.08 * h ** 0.5, d * 1.7), (w * 0.7, -0.08 * h ** 0.5, d * 1.7), 9, (0.04, 0.17), 0.014, seed + 3)
    return m


def _rahmen(L, b, d, c, stoff='metall', g=1.0):
    """Flacher Rahmen entlang einer offenen Linie (x, y): Vorderseite und Außenkante, sparsam."""
    k = np.gradient(L, axis=0); n = np.stack([k[:, 1], -k[:, 0]], 1); n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); mi = L.mean(0); n = np.where((((L - mi) * n).sum(1) < 0)[:, None], -n, n); A, B = L - n * b * 0.25, L + n * b * 0.75; z = len(L); P = np.concatenate([np.c_[A, np.full(z, d)], np.c_[B, np.full(z, d)], np.c_[B, np.full(z, d)], np.c_[B, np.zeros(z)]]); N = np.concatenate([np.tile([0, 0, 1.0], (2 * z, 1)), np.c_[n, np.zeros(z)], np.c_[n, np.zeros(z)]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; i = np.arange(z - 1); F = np.concatenate([np.stack([i, i + z, i + z + 1], 1), np.stack([i, i + z + 1, i + 1], 1), np.stack([i + 2 * z, i + 3 * z, i + 3 * z + 1], 1), np.stack([i + 2 * z, i + 3 * z + 1, i + 2 * z + 1], 1)])
    f = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); um = (f * N[F[:, 0]]).sum(1) < 0; F[um] = F[um][:, ::-1]; return M(P, N, uv(stoff, np.tile(s, 4), np.repeat([0, b, 0, d], z)), None, np.full(4 * z, g), F).f(c)


def gewaende(w, h, b, d, n=11, farben=STEIN, seed=1, spitz=0.45, stoff='eisstein', schluss=True, c_schluss=NAVY2, tl=0.24):
    """Keilsteine um einen Spitzbogen (Fuß y = 0, Vorderseite +z): Steine in Bogenrichtung, Schlussstein größer."""
    g = np.random.default_rng(seed); L = _bogenlinie(w, h, spitz, 40); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; n = n if nah() else max(5, n // 2); n |= 1; T = np.linspace(0, s[-1], n + 1); out = M(); ort_ = lambda t: np.array([np.interp(t, s, L[:, 0]), np.interp(t, s, L[:, 1])])
    for i in range(n):
        a, e = ort_(T[i]), ort_(T[i + 1]); mi = ort_((T[i] + T[i + 1]) / 2); r = e - a; l = np.linalg.norm(r); r = r / l; nn = np.array([-r[1], r[0]]); nn = nn if nn @ (mi - [0, h * 0.35]) > 0 else -nn; key = schluss and i == n // 2; br, dd = b * (1.35 if key else g.uniform(0.94, 1.06)), d * (1.25 if key else 1); c = c_schluss if key else farben[int(g.integers(len(farben)))]; q = kantholz(l * (1.25 if key else 1.06) - 0.012, br, dd, 0.022, stoff, c, teil=1, skal=min(1, STREIFEN[stoff][3] / br)) if S.art == 'pc' else quader(l * (1.25 if key else 1.06) - 0.012, br, dd, stoff, 0.022 if S.art == 'voll' else 0, 0, c, tl=tl, bs=1, streu=0.05, skal=min(1, STREIFEN[stoff][3] / br)); q = wackel(q, 0.004, 6) if S.art == 'voll' else q; A = np.eye(3); A[:2, 0] = r; A[:2, 1] = nn; A[2, 2] = np.linalg.det(A[:2, :2]); m_ = mi + nn * br / 2; out = out + q.mat(A).t(m_[0], m_[1], dd / 2)
    return out


# ------------------------------------------------------------------ Kegeldach mit Ziegeln und Schnee
def kegeldach(r, h, reihen=12, spalten=30, seed=1, farben=('#4478cc', '#5288dc', '#3a68b8', '#6a9ce8', '#335ca6'), kehle=0.22, schnee=0.5, knauf=True, ueb=0.10, kante=True, spitze=None, zapfen_=True, rund_=1.0):
    """Geschweiftes Kegeldach, Traufe y = 0 mit Halbmesser r, Spitze y = h: einzelne Ziegel, Goldtraufe, Schnee an der Spitze und auf einer Seite, Goldknauf."""
    def _dachringe(R, Y, La, h, r, z, n, farben, g):
        """Ziegelreihen als versetzte Ringe: je Ziegel eine Fläche in eigener Farbe und die Kante darunter (vier Dreiecke)."""
        s = La * np.linspace(0, 1, z + 1) ** 0.86; P, N, C, U, F, k = [], [], [], [], [], 0; Cf = np.array([lin(c) for c in farben]); l = np.hypot(h, r); nr, ny = h / l, r / l; d = 0.030 * r ** 0.5
        for i in range(z):
            ns = max(5, int(round(n * min(1, 0.45 + 0.8 * (i + 1) / z)))); w = (np.arange(ns + 1) + 0.5 * (i % 2)) * TAU / ns; a, b = w[:-1], w[1:]; ro, yo, ru, yu = R(s[i]), Y(s[i]), R(s[i + 1]), Y(s[i + 1]); rk, yk = ru + nr * d, yu + ny * d - 0.01 * h / z; ri = ru - nr * d * 0.8; yi = yk - ny * d * 0.4
            p = lambda w_, r_, y_: np.stack([np.sin(w_) * r_, np.full(ns, y_), np.cos(w_) * r_], 1); mi = (a + b) / 2; nn = np.stack([np.sin(mi) * nr, np.full(ns, ny), np.cos(mi) * nr], 1); nu = np.stack([np.sin(mi) * 0.5, np.full(ns, -0.86), np.cos(mi) * 0.5], 1); c = Cf[g.integers(len(Cf), size=ns)] * g.uniform(0.84, 1.16, (ns, 1)); u0 = g.uniform(0, 1, ns); br = TAU * ru / ns; lh = s[i + 1] - s[i]
            for q, (E, no, f) in enumerate((([p(a, ro, yo), p(b, ro, yo), p(b, rk, yk), p(a, rk, yk)], nn, (0.70, 0.70, 1.12, 1.12)), ([p(a, rk, yk), p(b, rk, yk), p(b, ri, yi), p(a, ri, yi)], nu, (0.62, 0.62, 0.4, 0.4)))):
                if q and (ns * z > 400 and i == 0): continue
                for e, fa, (uu, vv) in zip(E, f, ((0, 0.02), (br, 0.02), (br, 0.98), (0, 0.98))): P.append(e); N.append(no); C.append(c * fa); U.append(uv('ziegel', u0 + uu, np.full(ns, vv), 0.0, 1.0, band=True))
                j = np.arange(ns) + k; F += [np.stack([j, j + 2 * ns, j + ns], 1), np.stack([j, j + 3 * ns, j + 2 * ns], 1)]; k += 4 * ns
        P, N, F = np.concatenate(P), np.concatenate(N), np.concatenate(F); f = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); um = (f * N[F[:, 0]]).sum(1) < 0; F[um] = F[um][:, ::-1]; ok = np.linalg.norm(f, axis=1) > 1e-10; return M(P, N, np.concatenate(U), np.clip(np.concatenate(C), 0, 1), None, F[ok])
    pr = lambda t: (r * (t * (1 - kehle) + kehle * t ** 2.6), h * (1 - t) - 0.0 * t); tt = np.linspace(0, 1, 41); K = np.array([pr(t) for t in tt]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(K, axis=0), axis=1))]; La = s[-1]; R = lambda q: np.interp(q, s, K[:, 0]); Y = lambda q: np.interp(q, s, K[:, 1]); g = np.random.default_rng(seed); s0 = 0.05 * La
    def ort(q, x): q = q + s0; q = min(q, La); rr = max(R(q), 1e-3); w = x / rr; e = 0.01 * La; dr, dy = R(min(La, q + e)) - R(max(0, q - e)), Y(min(La, q + e)) - Y(max(0, q - e)); l = np.hypot(dr, dy); T = np.array([np.sin(w) * dr, dy, np.cos(w) * dr]) / l; N = np.array([np.sin(w) * -dy, dr, np.cos(w) * -dy]) / l; return np.array([np.sin(w) * rr, Y(q), np.cos(w) * rr]), T, N
    m = M(); nk = max(6, int(je(voll=36, pc=20, q=12, pcf=9, qf=7) * rund_))
    if fern(): kg = dreh(np.vstack([[0, h], duenn(K[1:], 0.03 * r)]), nk / max(S.q, 1e-6), 'ziegel', None, hart=180, laengs=False); kg.C = kg.C * lin(farben[1]); kg.C = kg.C * (1 - _dachschnee(kg.P, h, schnee, seed)[:, None]) + lin(SCHNEE[2]) * _dachschnee(kg.P, h, schnee, seed)[:, None]; m = m + kg
    else:
        if S.art == 'voll':
            m = m + dreh([(0, h * 0.985), *[(max(0.002, x - 0.02 * r), y - 0.012 * h) for x, y in K[4::6]], (r * 0.985, 0.0)], nk / max(S.q, 1e-6), 'ziegel', farben[-1], hart=180, laengs=False)
            zd = ziegeldach(ort, La - s0, TAU * r, reihen, spalten, farben, seed, 0.022 * r ** 0.4, 1.4, 0, 'ziegel', 0.012, 0.95, breite=lambda q: (0, TAU * max(R(q + s0), 0.03)))
            f = np.cross(zd.P[zd.F[:, 1]] - zd.P[zd.F[:, 0]], zd.P[zd.F[:, 2]] - zd.P[zd.F[:, 0]]); mi = zd.P[zd.F].mean(1); aus = np.c_[mi[:, 0], np.hypot(mi[:, 0], mi[:, 2]) * r / h, mi[:, 2]]   # ziegeldach prüft den Umlaufsinn nur am ersten Ziegel, der sitzt hier an der Spitze
            if (f * aus).sum() < 0: zd.F = zd.F[:, ::-1]; zd.N = -zd.N
            m = m + zd
        else: m = m + _dachringe(R, Y, La, h, r, max(3, int(round(reihen * je(pc=0.8, q=0.62)))), nk, farben, g)
    if schnee > 0 and not fern():   # Schnee: Haube an der Spitze, die auf der Wetterseite weit herunterreicht
        n = max(7, int(je(voll=44, pc=22, q=12) * rund_)); k = je(voll=9, pc=5 if rund_ > 0.8 else 3, q=3); th = np.linspace(0, TAU, n + 1); ph = g.uniform(0, TAU, 4); bis = np.clip(schnee * (0.62 + 0.55 * np.cos(th - 2.6) ** 1 * 0.6 + 0.16 * np.sin(4 * th + ph[0]) + 0.11 * np.sin(7 * th + ph[1])), 0.12, 0.98); P = np.zeros((n + 1, k + 2, 3)); dk = 0.055 * r ** 0.5
        for j in range(k + 2):
            q = np.linspace(0.02, 1, k + 1)[min(j, k)] * bis * La; hoch = dk * (1.15 - 0.4 * (q / La)) if j < k else dk * (0.95 if j == k else -0.15); rr = np.interp(q, s, K[:, 0]); y = np.interp(q, s, K[:, 1]); nr, ny = h / np.hypot(h, r), r / np.hypot(h, r); hoch = hoch * (1 + 0.25 * np.sin(5 * th + ph[2] + j)); P[:, j] = np.stack([np.sin(th) * (rr + nr * hoch), y + ny * hoch, np.cos(th) * (rr + nr * hoch)], 1)
        m = m + schneeton(nach_oben(_netz(P, n + 1, k + 2, 'schnee', TAU * r * 0.6, La, zu=True)), -0.12)
    if kante and not fern(): m = m + dreh([(r * 0.93, -0.055 * r ** 0.5), (r * 1.02, -0.05 * r ** 0.5), (r * 1.045, -0.01), (r * 1.02, 0.025), (r * 0.98, 0.03)], nk / max(S.q, 1e-6), 'metall', GOLD, 1.0, hart=40, laengs=False)
    if zapfen_ and S.art in ('voll', 'pc'):
        N = max(6, int(r * je(voll=22, pc=8)))
        for i in range(N): w = i * TAU / N + g.uniform(-0.12, 0.12); l = r * g.uniform(0.05, 0.22) * (0.6 + 0.8 * (np.sin(3 * w + seed) > 0)); m = m + zapfen(l, 0.022 * r ** 0.5, int(g.integers(1e6)), 6).t(np.sin(w) * r * 1.0, -0.05 * r ** 0.5, np.cos(w) * r * 1.0)
    if knauf and not fern():
        q = spitze or 0.10 * r ** 0.5; m = m + dreh(spline([(q * 0.55, -q * 0.6), (q * 0.75, 0), (q * 0.35, q * 0.5), (q * 0.30, q * 0.8), (q * 0.62, q * 1.25), (q * 0.62, q * 1.6), (q * 0.22, q * 2.1), (q * 0.12, q * 3.4), (0, q * 4.2)], je(voll=3, pc=1)), je(voll=14, pc=11, q=14), 'metall', GOLD, 1.0, hart=60).t(0, h, 0)
    return m


def _dachschnee(P, h, schnee, seed): w = np.arctan2(P[:, 0], P[:, 2]); t = 1 - P[:, 1] / h; return np.clip((schnee * (0.62 + 0.33 * np.cos(w - 2.6)) - t) * 8 + 0.5, 0, 1)


# ------------------------------------------------------------------ verschneite Nadelbäume
NADELN = {'gross': ['#155264', '#2a8490', '#58b8b2', '#bcf0e4'], 'mittel': ['#165c62', '#2e9084', '#64c0a8', '#c4f2de'], 'klein': ['#1c685e', '#3c9c88', '#78ceaa', '#d2f8e4']}


def _polster(T, seed=1, dicke=0.30, breite=0.86, mat='laub', ab=0.10):
    """Schneepolster auf Zweigen: T = Liste (Ansatz, Richtung, Länge, Breite, Durchhang, Hub). Alle auf einmal, folgt derselben Kurve wie nadelzweig()."""
    g = np.random.default_rng(seed); n = len(T)
    if not n: return M()
    p = np.array([q[0] for q in T]); d = norm(np.array([q[1] for q in T])); l = np.array([q[2] for q in T]); b = np.array([q[3] for q in T]); hg = np.array([q[4] for q in T]); s = norm(np.cross([0, 1.0, 0], d)); art = S.art
    nt, ns = {'voll': (8, 4), 'pc': (3, 2), 'pcm': (2, 2), 'q': (2, 2), 'qm': (1, 2), 'pcf': (1, 2), 'qf': (1, 1)}[art]
    if nt == 1 and ns == 1: t, q = np.array([ab, 0.55, 1.0, 0.55]), np.array([0, -1.0, 0, 1.0]); F = np.array([[0, 1, 2], [0, 2, 3]])
    elif nt == 1: t, q = np.array([ab, 0.55, 0.98, 0.55, 0.52]), np.array([0, -1.0, 0, 1.0, 0]); F = np.array([[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]])
    else:
        tt = np.linspace(ab, 1.0, nt + 1); qq = np.linspace(-1, 1, ns + 1); t, q = [x.ravel() for x in np.meshgrid(tt, qq, indexing='ij')]; F = bau._gitter(nt + 1, ns + 1)
    B = np.sin(np.clip(0.16 + 0.88 * t, 0, 1) * np.pi) ** 0.6; B = np.where(t >= 0.999, 0.10, B); zz = g.uniform(0, TAU, (n, 2)); W = B[None] * (b * breite)[:, None] * (1 + 0.22 * np.sin(9 * t[None] + zz[:, :1]) + 0.12 * np.sin(17 * t[None] + zz[:, 1:])); A = p[:, None] + d[:, None] * (t[None, :, None] * l[:, None, None]) - np.array([0, 1.0, 0]) * (hg * l)[:, None, None] * (t[None, :, None] ** 1.8)
    hoch = W * dicke * np.sqrt(np.clip(1 - q[None] ** 2, 0, 1)) * 1.5 + 0.045 * l[:, None] - 0.22 * W * np.abs(q[None]) ** 2; P = A + s[:, None] * (W * q[None] * 0.62)[..., None] + np.array([0, 1.0, 0]) * hoch[..., None]; k = len(t); PP = P.reshape(-1, 3); FF = (F[None] + np.arange(n)[:, None, None] * k).reshape(-1, 3); fn = np.cross(PP[FF[:, 1]] - PP[FF[:, 0]], PP[FF[:, 2]] - PP[FF[:, 0]]); um = fn[:, 1] < 0; FF[um] = FF[um][:, ::-1]; N = normalen(PP, FF); N = norm(N * 0.7 + np.array([0, 0.45, 0]) + 0.15 * norm(np.c_[PP[:, 0], PP[:, 1] * 0, PP[:, 2]]))
    m = M(PP, N, uv('schnee', (t[None] * l[:, None] + zz[:, :1]).ravel(), (q[None] * 0.5 * 0.08 + 0.04 + zz[:, 1:] * 0).ravel() * np.ones(n * k), 0.0, 0.7), None, None, FF); m.C = rampe(SCHNEE, np.clip(0.90 - 0.62 * np.abs(q[None]) ** 1.5 + 0.10 * t[None] - 0.16 * (t[None] < 0.2) + g.uniform(-0.08, 0.08, (n, 1)), 0, 1)).reshape(-1, 3); return m.stoff(mat)


def _lagen(n, a=0.25):
    """Höhen der Zweigkränze (0 unten, 1 oben): zur Spitze hin enger, weil die Zweige dort kürzer sind."""
    k = 0.70; return (1 - np.exp((np.arange(n) + a) / n * np.log(1 - k))) / k


def _stufentanne(h0, h1, R, farben, profil, seed, neig=0.0, haeng=0.42, br=0.40, schnee=0.75):
    """Fassung für die Ferne: dieselben hängenden Zweige mit Schneedecke wie nah, jeder aus wenigen Dreiecken, um einen dunklen Kern."""
    g = np.random.default_rng(seed); K, z, form, sf, bk = {'qf': (11, 7, ((0, 0), (.45, .50), (1, 0)), ((.36, .30), (.95, 0)), 1.55)}.get(S.art, (14, 9, ((0, 0), (.32, .50), (.47, .30), (.68, .38), (1, 0)), ((.04, 0), (.42, .33), (.94, 0)), 1.50))
    if h1 < 4: K = max(5, int(K * 0.75))
    L = []
    for i, t in enumerate(_lagen(K)):
        y = h0 + (h1 - h0) * t; rr = R * profil(t); zz = max(4, int(round(z * (0.52 + 0.48 * (1 - t)))))
        for k in range(zz):
            w = k * TAU / zz + i * 0.61 + g.uniform(-0.16, 0.16); l = rr * g.uniform(0.88, 1.12); d = np.array([np.cos(w), neig + 0.85 * t ** 7 - 0.02, np.sin(w)]); L.append((np.array([0, y, 0]) + d * 0.04, d, l, max(0.12, br * bk * l ** 0.72), haeng * (1.12 + 0.35 * t), 0.02 + 0.24 * t + 0.10 * np.dot(d, [-0.4, 0, 0.5]) + g.normal(0, 0.04), g.random() < schnee * (0.85 + 0.3 * t)))
    l = R * 0.16; L += [(np.array([0, h1 - l, 0]), np.array([np.cos(w) * 0.30, 1.0, np.sin(w) * 0.30]), l, l * 0.7, 0.0, 0.3, True) for w in (0.3, 2.4, 4.5)]
    P, C, F = fernzweige(L, farben, form, sf, SCHNEE)
    n, kr = {'qf': (5, 2)}.get(S.art, (6, 3)); t = np.linspace(0, 1, kr + 1); w = np.arange(n) * TAU / n; r = np.array([R * profil(x) * (0.42 - 0.20 * x) for x in t]); r[-1] = 0.02; y = h0 + (h1 - h0) * t * 0.97 - 0.06 * R * (1 - t); Q = np.stack([np.outer(r, np.cos(w)), np.repeat(y[:, None], n, 1), np.outer(r, np.sin(w))], 2).reshape(-1, 3); i = np.arange(n); k = (i + 1) % n
    fk = np.concatenate([np.concatenate([np.stack([a * n + i, a * n + k, (a + 1) * n + k], 1), np.stack([a * n + i, (a + 1) * n + k, (a + 1) * n + i], 1)][:1 if a == kr - 1 else 2]) if a < kr - 1 else np.stack([a * n + i, a * n + k, (a + 1) * n + i], 1) for a in range(kr)]) + len(P)
    ck = rampe(farben, np.repeat(0.02 + 0.10 * t, n)); P, C, F = np.concatenate([P, Q]), np.concatenate([C, ck]), np.concatenate([F, fk])
    N = norm(np.c_[P[:, 0], np.full(len(P), 0.55 * R), P[:, 2]]); fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); um = (fn * N[F].sum(1)).sum(1) < 0; F[um] = F[um][:, ::-1]; return M(P, N, streif('weiss', P[:, 0] * 0, 0.5), C, None, F).stoff('laub')


def fichte(a, h0, h1, R, farben, stamm_r, seed, quirle=20, je_q=9, haeng=0.42, br=0.38, schnee=0.75, profil=None, neig=0.0, grad=0.8, paare=13, rc='#8a6a5c', wurzel=0.9, spitze=True, fuss=True):
    """Verschneiter Nadelbaum: Stamm, hängende Zweige aus Nadelbüscheln, auf den Zweigen dicke Schneepolster; Lagen wiegen sich im Wind."""
    g = np.random.default_rng(seed); a += stamm([(0, -0.28, 0), (0, h1 * 0.12, 0), (0.02, h1 * 0.4, 0), (0, h1 * 0.75, 0)], [stamm_r * 1.15, stamm_r, stamm_r * 0.72, stamm_r * 0.28], 14, 'rinde', rc, wurzel, 0.4, 5, seed=seed); profil = profil or (lambda t: (1 - t) ** 0.88 * (0.93 + 0.07 * np.cos(t * 38)) + 0.06 * (1 - t) + 0.02)
    if S.art in ('pcf', 'qf'): a.wiege(_stufentanne(h0, h1, R, farben, profil, seed, neig, haeng, br, schnee), (0, h0, 0), grad, 3, (0.6, 0, 0.8)); return
    q_ = max(4, int(round(quirle * je(voll=1, pc=0.72, pcm=0.5, q=0.5, qm=0.46)))); z_ = max(4, int(round(je_q * je(voll=1, pc=0.78, pcm=0.62, q=0.62, qm=0.56)))); lagen = [[], [], []]; pol = [[], [], []]
    for i, t in enumerate(_lagen(q_)):
        y = h0 + (h1 - h0) * t; rr = R * profil(t); zz = max(4, int(round(z_ * (0.55 + 0.45 * (1 - t))))); lg = min(2, int(t * 3))
        for k in range(zz):
            w = k * TAU / zz + i * 0.61 + g.uniform(-0.16, 0.16); l = rr * g.uniform(0.86, 1.10); d = np.array([np.cos(w), neig + 0.85 * t ** 7 - 0.02, np.sin(w)]); b = max(0.10, br * l ** 0.72 * (quirle / q_) ** 0.38); hg = haeng * (1 + 0.45 * t); licht = 0.06 + 0.30 * t + 0.10 * np.dot(d, [-0.4, 0, 0.5]) + g.normal(0, 0.05); p = np.array([0, y, 0]) + d * 0.04; lagen[lg].append(nadelzweig(p, d, l, b, farben, licht, g, hg, paare))
            if g.random() < schnee * (0.8 + 0.3 * t): pol[lg].append((p, d, l * g.uniform(0.86, 0.97), b, hg))
    # Wipfeltrieb: aufrechte kleine Zweige um die Spitze
    for k in range(je(voll=7, pc=5, pcm=3, q=3)): w = k * 2.4; d = np.array([np.cos(w) * 0.55, 1.0, np.sin(w) * 0.55]); l = R * 0.13; lagen[2].append(nadelzweig(np.array([0, h1 - R * 0.13, 0]), d, l, br * l ** 0.72 * 1.2, farben, 0.55, g, 0.1, 5)); pol[2].append((np.array([0, h1 - R * 0.13, 0]), d, l * 0.9, br * l ** 0.72 * 1.1, 0.1))
    for i, L in enumerate(lagen):
        if not L: continue
        X = [np.concatenate([o[k] for o in L]) for k in range(6)]; P = X[0]; aus = norm(np.c_[P[:, 0], np.full(len(P), 0.55 * R * 0.6), P[:, 2]]); m = blaetter(P, X[1], X[2], X[3], X[4], X[5], 'nadel', je(voll=1, pc=0), 'halm', 'laub', 0.62, g, falz=0.22, haeng=0.16, licht=aus, quer=1.0, verl=(0.62, 1.25)) + _polster(pol[i], seed + i)
        if i == 0:   # dunkler Kern
            n = je(voll=16, pc=9, pcm=6, q=6); t = np.linspace(0, 1, je(voll=9, pc=5, pcm=4, q=4) + 1); pr = np.stack([R * np.array([profil(x) * (0.44 - 0.22 * x) for x in t]), h0 + (h1 - h0) * t * 0.97 - 0.06 * R * (1 - t)], 1); pr = np.vstack([[0, pr[0, 1] + 0.1], pr, [0, h1 - 0.02]]); kk = dreh(pr, n / max(S.q, 1e-6), 'halm', None, hart=180, laengs=False); kk.U = streif('weiss', kk.U[:, 0] * 0, 0.5); kt = (kk.P[:, 1] - h0) / (h1 - h0); kk.C = rampe(farben, 0.02 + 0.12 * kt); m = m + kk.stoff('laub')
        a.wiege(m, (0, h0 + (h1 - h0) * i / 3, 0), grad * (0.6 + 0.4 * i), 2 + i, (0.6, 0, 0.8), ph=i * 0.13)
    if fuss and nah(): a += rundhaube(stamm_r * 3.0, stamm_r * 0.7, seed + 9, 0.02, 0.05, 20, 4, spitz=stamm_r * 0.6, e=2.0)


# ------------------------------------------------------------------ Laub mit Schnee, kahle Äste
def wolkenkappe(b, seed=1, dicke=0.10, bis=62, stoffm='laub'):
    """Schneehaube auf einer Laubwolke b = (Mitte, Halbmesser): folgt ihrer Wölbung und endet in Lappen."""
    g = np.random.default_rng(seed); n, k = je(voll=26, pc=12, q=8, pcm=7, pcf=6, qm=6, qf=5), je(voll=6, pc=3, q=2, pcm=2, pcf=1, qm=1, qf=1); th = np.linspace(0, TAU, n + 1); ph = g.uniform(0, TAU, 3); b = np.asarray(b, float); c, h = b[:3], b[3:]; gz = np.radians(bis) * (1 + 0.16 * np.sin(3 * th + ph[0]) + 0.13 * np.sin(5 * th + ph[1])); P = np.zeros((n + 1, k + 2, 3))
    for j in range(k + 2):
        q = j / k if j <= k else 1.0; w = gz * q; d = np.stack([np.sin(w) * np.cos(th), np.cos(w), np.sin(w) * np.sin(th)], 1); dk = dicke * (1 - q ** 4) ** 0.5 * (1 + 0.25 * np.sin(2 * th + ph[2] + 3 * q) * q) if j < k else dicke * (0.55 if j == k else -0.25); P[:, j] = c + d * h * 0.97 + norm(d / h) * (dk if np.ndim(dk) == 0 else dk[:, None])
    m = _netz(P, n + 1, k + 2, 'schnee', TAU * h[0] * 0.7, h[1] * 1.4, zu=True); f = np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]]); ok = np.linalg.norm(f, axis=1) > 1e-12; m.F, m.K = m.F[ok], m.K[ok]; return schneeton(nach_oben(m)).stoff(stoffm)


def frostlaub(a, B, n, la, br, farben, form='spitz', seed=1, stamm_=None, grad=1.2, dicke=None, bis=60, zyk=2, zusatz=None, **k):
    """Laubwolken mit Schneehauben; jede wiegt sich für sich."""
    B = np.asarray(B, float)
    for i, m in enumerate(krone(B, n, la, br, farben, form, seed, **k)):
        b = B[i]; m = m + wolkenkappe(b, seed * 7 + i, dicke or 0.27 * b[4], bis)
        if zusatz: m = m + zusatz(i, b)
        p = stamm_ if stamm_ is not None else np.array([b[0] * 0.4, b[1] - b[4], b[2] * 0.4]); w = np.arctan2(b[2] - p[2], b[0] - p[0]); a.wiege(m, (p + b[:3]) / 2, grad, zyk + i % 3, (np.sin(w), 0, -np.cos(w)), ph=(i * 0.377) % 1)


def kahlbaum(a, pfad, radien, rc, seed, n1=9, n2=4, l=0.36, ab=0.34, wurzel=1.0, wh=0.6, stoff='rinde', auf=0.55, rf=0.52, schnee=0.8, dunkel=0.8, krumm=0.24):
    """Kahler Baum: Stamm, Äste erster und zweiter Ordnung, Zweige; auf den Ästen liegt Schnee."""
    A = np.asarray(pfad, float); H = A[-1, 1]; g = np.random.default_rng(seed); a += stamm(pfad, radien, 18, stoff, rc, wurzel, wh, 6, rille=0.08, seed=seed, dunkel=dunkel); n1_ = je(voll=n1, pcm=n1, pcf=max(5, int(n1 * 0.7)), q=n1, qm=max(5, int(n1 * 0.7)), qf=max(4, int(n1 * 0.5)))
    for i in range(n1_):
        t = ab + (0.97 - ab) * (i + 0.5) / n1_; p = bei(A, t); w = i * GOLDW + g.uniform(-0.4, 0.4); L = H * l * (1.15 - 0.75 * t) * g.uniform(0.75, 1.2); r = float(np.interp(t, np.linspace(0, 1, len(radien)), radien)) * rf; d = norm(np.array([np.cos(w), auf + g.uniform(-0.15, 0.25), np.sin(w)])); Q = [p]; q = p.copy(); dd = d.copy(); m_ = 5 if nah() else 2
        for k in range(m_): q = q + dd * L / m_; Q.append(q.copy()); dd = norm(dd + g.normal(0, krumm, 3) + np.array([0, 0.10, 0]))
        rr = r * np.interp(np.linspace(0, 1, m_ + 1), [0, 0.2, 0.4, 0.6, 0.8, 1], [1.25, 0.95, 0.72, 0.5, 0.30, 0.08]); a += stamm(Q, list(rr), 9, stoff, rc, rille=0.06 if S.art == 'voll' else 0, seg=2, zu=False, seed=i, dunkel=1.0)
        if g.random() < schnee: Z = [bei(Q, u) + [0, float(np.interp(u, np.linspace(0, 1, m_ + 1), rr)) * 0.55, 0] for u in (np.linspace(0.05, 0.80, 6) if nah() else (0.1, 0.45, 0.8))]; a += schneelauf(Z, r * 0.95, r * 0.8, seed * 5 + i, 3, 0.3)
        if fern(): continue
        for j in range(je(voll=n2, pc=n2 - 1, pcm=1, q=1, qm=1)):
            u = 0.3 + 0.6 * (j + 0.5) / n2; e = bei(Q, u); s = norm(d + g.normal(0, 0.75, 3) + np.array([0, 0.25, 0])); l2 = L * g.uniform(0.28, 0.5) * (1.2 - u * 0.5); R2 = r * 0.42 * (1.1 - u * 0.6); z = [e, e + s * l2 * 0.5 + g.normal(0, 0.06 * l2, 3), e + norm(s + g.normal(0, 0.35, 3)) * l2]; a += stamm(z, [R2, R2 * 0.6, R2 * 0.12], 6, stoff, rc, rille=0, seg=2, zu=False, seed=j, dunkel=1.0)
            if S.art in ('voll', 'pc') and g.random() < schnee: a += schneelauf([bei(z, u_) + [0, R2 * 0.4, 0] for u_ in (0.05, 0.4, 0.75)], R2 * 1.0, R2 * 1.0, i * 9 + j, 3)
            if S.art == 'voll':
                for k in range(2): f = bei(z, 0.45 + 0.35 * k); a += stamm([f, f + norm(s + g.normal(0, 0.8, 3)) * l2 * 0.4], [R2 * 0.4, R2 * 0.06], 4, stoff, rc, rille=0, zu=False, dunkel=1.0)

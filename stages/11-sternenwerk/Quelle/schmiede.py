"""Schmiede des Sternenwerks: Bedienflächen aus Gold, Email und Edelstein. Baut auf dem Kern der Zauberbilder auf (Netze mit Farbe je Ecke, bewegte Teile als Daten).
Ein Stück = ein Netz = ein Zeichenaufruf. Bildebene xy, Betrachter vor +z. Arten (je Ecke) liest sternenwerk.js."""
import sys, os
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HIER + '/../../0-zauberbilder/Quelle', HIER]
import kern
from kern import *
import rahmen as rz
from rahmen import stein, schnecke

SILBER, GLUT, FLUESS, FEDER, SCHEIN, FUNKE_, LAUF, FLAECHE, GOLD, KRISTALL, STAUB, SCHEIBE, EMAIL, LEDER = 0, 1, 2, 3, 4, 5, 8, 9, 10, 11, 12, 13, 14, 15
NACHT, BLAU, TIEF, EIS, WARM, PERLE, ROSE = '#0d1f4a', '#1d4f9a', '#081331', '#7ef4ea', '#ffd27a', '#f4ecd8', '#ff7f9a'
G1, G2, G3 = '#e2b45c', '#70451a', '#ffe3a0'   # Gold, Vertiefung, Kante


class Stueck(Szene):
    """Wie Szene, aber ohne Fenster: nur Umgebungsschatten, eigener Maßstab für die 16-Bit-Lage."""
    def __init__(s, name, titel, mass=1.0, weit=.03, **extra): super().__init__(name, titel, 1, 1); s.mass, s.weit, s.extra = mass, weit, extra
    def fertig(s):
        from strahlen import ao
        if s.extra.get('art') in ('platte', 'roehre'): return s   # dehnbar: Schatten stimmt erst im Spiel
        off = 0; P, F, N = [], [], []
        for x in s.St: x['ab'] = off; P.append(x['P']); F.append(x['F'] + off); N.append(x['N']); off += len(x['P'])
        P, F, N = np.concatenate(P), np.concatenate(F), np.concatenate(N); fern = np.concatenate([np.full(len(x['F']), x['a'] in (SCHEIN, FUNKE_, STAUB, SCHEIBE, FLAECHE) or bool(x['nur'] and 'voll' not in x['nur'] and 'pc' not in x['nur'])) for x in s.St])
        art = np.concatenate([np.full(len(x['P']), x['a']) for x in s.St]); o = ao(P, N, F[~fern], s.weit, n=10 if SCHNELL else 32, eps=s.weit * .012); o = np.where(np.isin(art, (GLUT, SCHEIN, FUNKE_, STAUB, SCHEIBE, KRISTALL, FLAECHE, LAUF, FLUESS)), 1.0, .30 + .70 * o)
        for x in s.St: x['C'] = x['C'] * o[x['ab']:x['ab'] + len(x['P'])][:, None]
        return s


def blatt(l=.08, b=.022, roll=.9, zack=5, farbe=G1, n=12, dick=.004):
    """Spitzes Zierblatt mit Mittelrippe und gewelltem Rand, wächst nach +y, Spitze rollt nach vorn."""
    nv = je(20, 10, 4); u, v = np.meshgrid(np.array([-1, -.5, 0, .5, 1.0] if L.stufe != 'q' else [-1, 0, 1.0]), np.linspace(0, 1, nv + 1), indexing='ij'); br = b * np.sin(np.pi * v ** .82) ** .85 * (1 + .10 * np.cos(v * zack * TAU) * (np.abs(u) > .9)) + b * .06 * (1 - v); y = l * (v - .16 * v ** 3 * roll); z = l * (.30 * v ** 2 - .10 * np.sin(v * np.pi)) * roll + b * (.42 * (1 - np.abs(u)) ** .8 - .10 * np.abs(u)) * np.sin(np.pi * np.clip(v * .92 + .06, 0, 1)) + dick * .6
    P = np.stack([u * br, y, z], -1).reshape(-1, 3); F = bau._gitter(u.shape[0], nv + 1); N = normalen(P, F, None)
    if N[:, 2].mean() < 0: F = F[:, ::-1]; N = -N
    # Mittelrippe hart: Normalen der beiden Hälften leicht nach außen kippen
    N = N + np.c_[np.sign(u.reshape(-1)) * .35 * (np.abs(u.reshape(-1)) > .1), 0 * u.reshape(-1), 0 * u.reshape(-1)]; N /= np.linalg.norm(N, axis=1, keepdims=True); r = np.abs(u.reshape(-1)); return M(P, N, None, mix(G3, G2, np.clip(r * .75 - .05 + .25 * (1 - v.reshape(-1)) ** 3, 0, 1)) * lin('#ffffff') if farbe == G1 else mix(farbe, G2, r * .5), np.full(len(P), .72), F)
def acht(w, h, e):
    """Umriss mit abgeschrägten Ecken (gegen den Uhrzeigersinn)."""
    w, h = w / 2, h / 2; return np.array([[-w + e, -h], [w - e, -h], [w, -h + e], [w, h - e], [w - e, h], [-w + e, h], [-w, h - e], [-w, -h + e]])
def kranz(n, r0, r1, b, z=0, d=.002, farbe=G3, krumm=0.0, woelb=0.0):
    """Strahlenkranz: n Zacken von r0 bis r1, abwechselnd gerade und geflammt."""
    m = M()
    for i in range(n):
        k = i % 2; l = r1 - r0; f = np.array([[r0, -b], [r0 + l * .5, -b * (.62 if k else .8) + krumm * k * b], [r0 + l * (1 if not k else .82), krumm * k * b * 2], [r0 + l * .5, b * (.62 if k else .8) + krumm * k * b], [r0, b]]); m += platte(f, d, d * .4, c=farbe, g=.7, unten=False, woelb=woelb or d * .8).r(0, 0, i * 360 / n)
    return m.t(0, 0, z)
def teilung(r, n, lang=.005, kurz=.003, b=.0006, z=0, farbe=G3, d=.0008, alle=5):
    """Gradteilung wie auf einem Astrolabium."""
    m = M()
    for i in range(n): l = lang if i % alle == 0 else kurz; m += quader(l, b * (1.5 if i % alle == 0 else 1), d, f=0, c=farbe, g=.7).t(r - l / 2, 0, z).r(0, 0, i * 360 / n)
    return m
def perlkette(pts, r, farbe=G3, n=8, m=5): return sum((kugel(r, p, farbe, n, m) for p in pts), M())
def fassung_stein(s, r, farbe, x=0, y=0, z=0, teil=0, p=0.0, h=None, krallen=6, n=8, w=2.5):
    """Edelstein in Krallenfassung."""
    f = M(); a = np.linspace(0, TAU, je(41, 25, 13)); f += rohr(np.stack([np.cos(a) * r * 1.12, np.sin(a) * r * 1.12, 0 * a], 1), r * .16, je(10, 8, 5), geschlossen=True, c=G3, g=.75) + rohr(np.stack([np.cos(a) * r * 1.34, np.sin(a) * r * 1.34, 0 * a - r * .14], 1), r * .10, je(8, 6, 4), geschlossen=True, c=G1, g=.6)
    for i in range(krallen): q = i / krallen * TAU + .26; f += rohr([(np.cos(q) * r * 1.22, np.sin(q) * r * 1.22, -r * .1), (np.cos(q) * r * 1.16, np.sin(q) * r * 1.16, r * .26), (np.cos(q) * r * .92, np.sin(q) * r * .92, r * .40)], lambda t: r * (.13 - .05 * t), 6, c=G3, g=.75)
    s.dazu(f.t(x, y, z), teil, GOLD, w=1.2); s.dazu(schliff(r, farbe, n, h).t(x, y, z), teil, KRISTALL, p=p, q=1.0 if farbe == '#ffffff' else 0.0, w=w)
def schliff(r, farbe, n=8, h=None):
    """Brillantschliff: Tafel, Krone mit Stern- und Rundistfacetten, nach +z."""
    h = r * .55 if h is None else h; a = np.arange(n) * TAU / n; b = a + TAU / n / 2; P = np.vstack([np.stack([np.cos(b) * r, np.sin(b) * r, 0 * a - r * .06], 1), np.stack([np.cos(a) * r * .86, np.sin(a) * r * .86, 0 * a + h * .52], 1), np.stack([np.cos(b) * r * .56, np.sin(b) * r * .56, 0 * a + h], 1), [[0, 0, h * 1.04]]]); F = []
    for i in range(n): j = (i + 1) % n; F += [[i, n + j, n + i], [i, j, n + j], [n + i, n + j, 2 * n + i], [n + j, 2 * n + j, 2 * n + i], [2 * n + i, 2 * n + j, 3 * n]]
    F = np.array(F); PF = P[F].reshape(-1, 3); fn = np.cross(PF[1::3] - PF[::3], PF[2::3] - PF[::3]); ok = np.linalg.norm(fn, axis=1) > 1e-16; fn = fn / np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-18); fl = fn[:, 2] < 0; F2 = np.arange(len(PF)).reshape(-1, 3); F2[fl] = F2[fl][:, ::-1]; fn[fl] *= -1
    return M(PF, np.repeat(fn, 3, 0), None, np.clip(np.repeat(lin(farbe)[None] * (.75 + .5 * R.random((len(F), 1))), 3, 0), 0, 1), np.ones(len(PF)), F2[ok])
def tropfen(r, l, farbe, n=8):
    """Geschliffener Tropfen, hängt nach -y, Aufhängung im Ursprung."""
    y = np.array([0, -.18, -.45, -.72, -.92, -1.0]) * l; q = np.array([.04, .30, .72, 1.0, .72, .08]) * r; a = np.arange(n) * TAU / n; P = np.vstack([np.stack([np.cos(a + (k % 2) * np.pi / n) * q[k], np.full(n, y[k]), np.sin(a + (k % 2) * np.pi / n) * q[k]], 1) for k in range(6)]); F = []
    for k in range(5):
        for i in range(n): j = (i + 1) % n; A, B, C_, D = k * n + i, k * n + j, (k + 1) * n + i, (k + 1) * n + j; F += [[A, B, C_], [B, D, C_]] if k % 2 else [[A, B, D], [A, D, C_]]
    F = np.array(F); PF = P[F].reshape(-1, 3); fn = np.cross(PF[1::3] - PF[::3], PF[2::3] - PF[::3]); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-18); ce = PF.reshape(-1, 3, 3).mean(1); fl = (fn[:, 0] * ce[:, 0] + fn[:, 2] * ce[:, 2]) < 0; F2 = np.arange(len(PF)).reshape(-1, 3); F2[fl] = F2[fl][:, ::-1]; fn[fl] *= -1
    return M(PF, np.repeat(fn, 3, 0), None, np.clip(np.repeat(lin(farbe)[None] * (.75 + .5 * R.random((len(F), 1))), 3, 0), 0, 1), np.ones(len(PF)), F2)
def kette(a, b, n, r=.0011, farbe=G1):
    """Kettenglieder zwischen zwei Punkten."""
    a, b = V(*a), V(*b); m = M(); l = np.linalg.norm(b - a) / n; d = (b - a) / np.linalg.norm(b - a); w = np.degrees(np.arctan2(d[1], d[0]))
    for i in range(n): q = np.linspace(0, TAU, je(13, 9, 5)); g = rohr(np.stack([np.cos(q) * l * .68, np.sin(q) * l * .36, 0 * q], 1), r, je(6, 5, 3), geschlossen=True, c=farbe, g=.7); m += (g.r(90, 0, 0) if i % 2 else g).r(0, 0, w).t(*(a + d * l * (i + .5)))
    return m
def ranke(pts, r0, r1=.0012, farbe=G1, n=6, k=8): return rohr(spline(pts, je(n, n, 3)), lambda t: r0 * (1 - t) + r1 * t, k, c=farbe, g=.62)
def bogenpunkte(r, a0, a1, n, ry=None): a = np.radians(np.linspace(a0, a1, n)); return np.stack([np.cos(a) * r, np.sin(a) * (ry or r), 0 * a], 1)
def scheinkarte(r, farbe, p=0.0):
    """Lichtschein: Karte, die der Shader zum Auge dreht. Mitte im Ursprung."""
    P = np.array([[-r, -r, 0], [r, -r, 0], [r, r, 0], [-r, r, 0]], float); return M(P, np.array([[-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0]], float) * .5 ** .5, None, np.tile(lin(farbe), (4, 1)), None, np.array([[0, 1, 2], [0, 2, 3]]))


# ---------------------------------------------------------------- Leiste: Perlstab, Emailkehle, gedrehte Kordel, Blattkante. Gleiche Rechnung in sternenwerk.js (RELIEF)
BR = .046
PROF = np.array([[-.004, -.010], [0, .0035], [.0015, .0062], [.0040, .0070], [.0065, .0058], [.0080, .0036], [.0105, .0020], [.0140, .0014], [.0175, .0022], [.0200, .0040], [.0215, .0064], [.0240, .0098], [.0275, .0118], [.0310, .0100], [.0335, .0070], [.0350, .0060], [.0385, .0078], [.0420, .0062], [.0450, .0020], [.0460, -.010]])
KEHLE = (.0082, .0203)
def relief(A, X, L):
    n1, n2, n3 = max(1, round(L / .0066)), max(1, round(L / .0128)), max(1, round(L / .0105))
    q = ((A / L * n1) % 1 - .5) * 2; perl = np.exp(-((X - .0040) / .0021) ** 2) * .0022 * (np.sqrt(np.maximum(0, 1 - q * q)) - .55)
    s = ((A / L * n2 + (X - .0275) * 62) % 1); kordel = np.exp(-((X - .0275) / .0052) ** 4) * .0026 * (np.sin(s * np.pi) ** .7 - .62)
    b = ((A / L * n3) % 1 - .5) * 2; bl = np.exp(-((X - .0390) / .0040) ** 4) * .0020 * (np.sqrt(np.maximum(0, 1 - b * b * .92)) - .6 - .5 * np.exp(-(b / .12) ** 2)); return perl, kordel, bl
def leisten(w, h, fein):
    aus, em = M(), M(); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(PROF, axis=0), axis=1))]
    if fein: ss = np.unique(np.r_[np.linspace(0, s[-1], 34 if L.stufe == 'voll' else 24), s[[1, 5, 9, 14]]]); X, Z = np.interp(ss, s, PROF[:, 0]), np.interp(ss, s, PROF[:, 1])
    elif L.stufe != 'q': X, Z = PROF[:, 0], PROF[:, 1]
    else: q = PROF[[0, 1, 3, 5, 9, 12, 15, 17, 18, 19]]; X, Z = q[:, 0], q[:, 1]
    um = 2 * (w + h); start = [0, w, w + h, 2 * w + h]
    for k, Lg in enumerate((w, h, w, h)):
        nu = max(2, int(Lg / (.0016 if L.stufe == 'voll' else .0021))) if fein else 2; u = np.linspace(-1, 1, nu); A = u[:, None] * (Lg / 2 + X[None]); XX = np.broadcast_to(X, A.shape).copy(); T = np.zeros_like(A)
        if fein: T = sum(relief(A, XX, Lg)); T = T * np.clip((Lg / 2 + XX - np.abs(A)) / .008, 0, 1)
        P = np.stack([A, -(h if k % 2 == 0 else w) / 2 - XX, np.broadcast_to(Z, A.shape) + T], -1).reshape(-1, 3); F = bau._gitter(len(u), len(X)); m = M(P, None, None, None, None, F); m.N = normalen(P, F, None)
        if m.N[:, 2].mean() < 0: m.F = m.F[:, ::-1]; m.N = -m.N
        x = XX.reshape(-1); hoch = np.clip(T.reshape(-1) / .0022 + .55, 0, 1) if fein else np.full(len(P), .6); m.C = mix(mix(G2, G1, hoch), G3, np.clip(hoch * 1.7 - 1.0, 0, 1) * .85); m.G = np.full(len(P), .6)
        R_ = rot(0, 0, k * 90); m.P = m.P @ R_.T; m.N = m.N @ R_.T; m.U = np.stack([(start[k] + (A.reshape(-1) + Lg / 2).clip(0, Lg)) / um, x], 1)
        kx = x[m.F].mean(1); ke = (kx > KEHLE[0]) & (kx < KEHLE[1]); a, b = m.kopie(), m.kopie(); a.F = m.F[~ke]; b.F = m.F[ke]; b.C = mix(TIEF, BLAU, np.clip((x - KEHLE[0]) / (KEHLE[1] - KEHLE[0]), 0, 1)); b.G = np.full(len(P), .9); aus += a; em += b
    return aus, em

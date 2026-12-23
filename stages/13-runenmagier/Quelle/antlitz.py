"""Gesichter: Kopfform, eingelassene Lider, Augen, Brauen und ein Mund, der sich wirklich öffnet.
Der Mund ist ein eigenes, geordnetes Netz (Oberlippe, Unterlippe, Mundraum), das nahtlos in der Haut sitzt: Knochen Kiefer öffnet, Winkel1/Winkel-1 lächeln, Mund hebt die Oberlippe.
Maße in Kopfeinheiten: x zur Seite, y nach oben, z nach vorn, Ursprung zwischen den Augen."""
from wteile import *
from wesen import V3
import sdfn as S3
from scipy.spatial import cKDTree
from bau import rohr, spline, flaeche, kugel
TAU = 2 * np.pi; sin, cos = np.sin, np.cos
weich = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1))


def _farbe(c, f):
    v = np.clip(lin(c) * f, 0, 1) if isinstance(c, str) else np.clip(np.asarray(c) * f, 0, 1); v = np.where(v <= .0031308, v * 12.92, 1.055 * v ** (1 / 2.4) - .055); return '#%02x%02x%02x' % tuple(int(round(float(x) * 255)) for x in v)


def gitter(P, zu=False):
    """Netz aus einem Punktgitter (n × m × 3) mit glatten Normalen; zu = in m-Richtung geschlossen."""
    n, m = P.shape[:2]; I = np.arange(n * m).reshape(n, m); J = np.concatenate([I, I[:, :1]], 1) if zu else I
    a, b, c, d = J[:-1, :-1].ravel(), J[1:, :-1].ravel(), J[1:, 1:].ravel(), J[:-1, 1:].ravel(); F = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]); V = P.reshape(-1, 3)
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N = np.zeros_like(V)
    for i in range(3): np.add.at(N, F[:, i], fn)
    return V, norm(N + 1e-15), F


def insel(P):
    """Texturkoordinaten eines Punktgitters: Bogenlängen längs (Mittelspalte) und quer (je Zeile)."""
    n, m = P.shape[:2]; a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=-1).mean(1))]; b = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=-1), 1)], 1); return np.stack([np.repeat(a[:, None], m, 1), b], -1).reshape(-1, 2)
def netz_aus(V, N, F, C=None, stoff='weiss'):
    n = len(V); return M(V, N, np.tile(streif(stoff, .1, .5), (n, 1)), np.ones((n, 3)) if C is None else C, np.zeros(n), F)


NASEN = dict(   # Rücken [(y, z, r)…], Spitze (y, z, rx, ry, rz), Flügel (x, y, z, rx, ry, rz), Nasenloch (x, y, z, r), Weichheit
    stups=([(.046, .186, .0105), (.004, .2005, .0115), (-.030, .2180, .0145)], (-.0385, .2235, .0178, .0150, .0165), (.0168, -.0455, .2095, .0098, .0092, .0128), (.0088, -.0528, .2185, .0046), .015),
    rund=([(.054, .190, .0150), (.006, .2100, .0165), (-.030, .2300, .0195)], (-.0385, .2340, .0225, .0190, .0200), (.0225, -.0455, .2140, .0128, .0120, .0165), (.0118, -.0560, .2260, .0060), .018),
    knolle=([(.054, .190, .0180), (.004, .2120, .0215), (-.026, .2330, .0260)], (-.0345, .2390, .0350, .0300, .0300), (.0320, -.0420, .2160, .0185, .0170, .0205), (.0165, -.0610, .2290, .0076), .020),
    kobold=([(.056, .186, .0190), (.012, .2100, .0250), (-.020, .2440, .0275)], (-.0460, .2830, .0235, .0215, .0300), (.0270, -.0370, .2230, .0190, .0170, .0230), (.0140, -.0545, .2360, .0066), .022),   # lang und hängend
    spitz=([(.054, .188, .0130), (.006, .2080, .0135), (-.026, .2320, .0140)], (-.0345, .2400, .0145, .0130, .0180), (.0172, -.0440, .2140, .0098, .0100, .0150), (.0092, -.0520, .2260, .0050), .015),
    kraft=([(.062, .192, .0185), (.012, .2150, .0205), (-.028, .2320, .0230)], (-.0370, .2370, .0265, .0210, .0220), (.0275, -.0440, .2150, .0150, .0140, .0190), (.0145, -.0575, .2280, .0070), .018))


def kopf(w, haut, k=1.0, mitte=(0, .262, .012), breit=1.0, kinn=1.0, kinnh=0.0, nase='rund', nr=1.0, ohr='rund', iris='#3a86d8', auge=1.0, ax=.093, ay=.004, lippe='#b8604e', mund=.0, braue='#ffffff', bd=1.0, bw=0.0, bh=0.0, wimpern=False, lidc=None, wange='#e07060', wk=.35, mb=1.0, hals=.082, offen=1.0, bruecke=.0, schatten='#7a3a30', leucht=.35, muster=None, voll=None, aug=None, braustoff='halm'):
    """mund: Lächeln in Ruhe (Meter); bw: Neigung der Brauen in Grad (+ = freundlich), bh Höhe; offen: Lidöffnung; wimpern: weiche Züge mit Wimpern; voll: Fülle der Lippen; braustoff 'metall': glatte aufgelegte Brauen (Masken)."""
    fein = bool(wimpern); kinnh = kinnh - (.012 if fein else 0); n0 = w.P['Head']; C0 = n0 + V3(*mitte) * k; H = lambda x, y, z, *r: (C0[0] + x * k, C0[1] + y * k, C0[2] + z * k, *[q * k for q in r]); w.H, w.kk, w.C0, w.hautf = H, k, C0, haut
    g = w.g('gesicht', 'haut', anteil=1.7, vox=.0040 * k, k=.03, mass=.55, amp=.12 if fein else .24, saum=.5); g.fest = 11000; g.fein_teil = True
    E = lambda p, r, c=haut, kn='Head', q=None, dreh=None, op=0: g.ei(kn, H(*p), tuple(x * k for x in r), c, dreh, None if q is None else q * k, op)
    for s in (1, -1): w.knochen(f'Braue{s}', 'Head', H(s * .085, .085 + bh, .175))
    w.knochen('Kiefer', 'Head', H(0, -.060, .02)); b, j = breit, breit * (.55 + .45 * kinn)
    # Schädel, Mittelgesicht, Kiefer, Kinn
    E((0, .048, -.022), (.232, .222, .226), q=.05); E((0, -.030, .030), (.186 * b, .150, .170), q=.05)
    g.kette('Head', [H(0, .120, -.012, .300), H(0, -.200, .085, (.104 if fein else .122) * (.4 + .6 * j))], haut, k=.04 * k, op=2)   # nach unten verjüngen
    E((0, -.098, .062), ((.124 if fein else .140) * j, .092, .122), kn='Kiefer', q=.05)
    for s in (1, -1):
        g.kette(['Head', 'Kiefer', 'Kiefer'], [H(s * (.150 if fein else .156) * b, -.046, .010, .038 if fein else .044), H(s * (.122 if fein else .112) * j, -.118, .052, .038 if fein else .042), H(s * .030 * kinn, -.168 - kinnh, .104, .034)], haut, k=.055 * k)
        E((s * .100 * b, -.052, .116), (.068, .052, .060), q=.045); E((s * .132 * b, -.024, .086), (.050, .034, .052), q=.045)   # Wange und Wangenknochen
    E((0, -.174 - kinnh, .122), (.046 * kinn, .034, .042), kn='Kiefer', q=.026)
    E((0, -.104, .138), (.066, .046, .056), q=.035)   # Rundung um den Mund
    g.kette('Head', [H(-.146, .058, .142, .022), H(-.072, .074, .180, .023), H(0, .062, .190, .020), H(.072, .074, .180, .023), H(.146, .058, .142, .022)], haut, k=.035 * k); E((0, .120, .116), (.146, .080, .088), q=.05)
    # Augen: Höhle, Lidwulst über dem Augapfel, mandelförmige Öffnung
    az, r = .1385, .0600 * auge; dr = 9.0; w.lidmass = lm = dict(ax=ax, ay=ay, az=az, r=r, dr=dr, offen=offen)
    for s in (1, -1): E((s * ax * 1.07, ay + .010, .249), (.064 * auge, .042 * auge, .046), q=.030, dreh=(0, s * 16, 0), op=1)
    for s in (1, -1): E((s * ax, ay, az), (r * 1.150, r * 1.125, r * 1.150), q=.013)
    # Nase
    R, T, A, L, q_ = NASEN[nase]; g.kette('Head', [H(0, y + (bruecke if i == 0 else 0), z, r_ * nr) for i, (y, z, r_) in enumerate(R)], haut, k=q_ * k)
    E((0, T[0], T[1]), tuple(x * nr for x in T[2:]), q=.010); [E((s * A[0] * nr, A[1], A[2]), tuple(x * nr for x in A[3:]), q=.0095) for s in (1, -1)]
    for s in (1, -1): E((s * L[0] * nr, L[1], L[2]), (L[3] * nr, L[3] * .72 * nr, L[3] * 1.5), q=.0035, dreh=(-18, s * 12, 0), op=1); g.farbe[-1] = lin(haut)
    # Mandelöffnung nach der Nase, damit sie frei bleibt
    for s in (1, -1): g.kette('Head', [H(*p, r_) for p, r_ in _mandel(s, lm)], haut, k=.0045 * k, op=1)
    g.kette('Head', [H(0, -.066, .2235, .0040), H(0, -.090, .2150, .0052)], haut, k=.013 * k, op=1)   # Rinne unter der Nase
    # Ohren
    for s in (1, -1):
        if ohr == 'rund':
            E((s * .222 * b, -.010, -.014), (.022, .052, .036), q=.012, dreh=(0, s * -20, s * -6)); E((s * .246 * b, -.006, -.002), (.013, .034, .021), q=.007, dreh=(0, s * -20, 0), op=1)
            L_ = [H(s * (.238 * b + .004 * sin(t)), -.010 + .046 * cos(t), -.014 - .031 * sin(t) * (1 if sin(t) > 0 else .7), .0085) for t in np.linspace(-.9, 3.6, 11)]; g.kette('Head', L_, haut, k=.006 * k); E((s * .238 * b, -.054, .004), (.011, .015, .012), q=.010)
        elif ohr:
            q = ohr; g.kette('Head', [H(s * .205 * b, -.030, .000, .034), H(s * .275 * b, .010, -.022, .036), H(s * (.275 * b + .115 * q), .075 * q + .01, -.055, .006)], haut, sx=1.0, sy=.42, seite=(0, 1, 0), k=.016 * k)
            g.kette('Head', [H(s * .235 * b, -.022, .030, .018), H(s * .285 * b, .012, .008, .020), H(s * (.275 * b + .070 * q), .055 * q, -.022, .005)], '#c87a60', sy=.5, seite=(0, 1, 0), k=.008 * k, op=1)
    w.ohren = [(V3(s * (.262 * b), -.006 if ohr == 'rund' else .012, -.010) * k, V3(.085, .060, .046) * k * (1 if ohr == 'rund' else .86), (.222 * b if ohr == 'rund' else .254) * k) for s in (1, -1)] if ohr else []
    if hals: g.kette([getattr(w, 'rumpf', 'Body'), 'Head'], [(0, n0[1] - .11, -.01, hals), (0, n0[1] + .02, -.004, hals * .96), (0, n0[1] + .13, .0, hals)], haut, k=.03)
    g.fertig(); lidc = lidc or haut
    augen(w, H, k, ax, ay, az, r, iris, lidc, offen, haut, leucht, wimpern, **{**dict(dreh_=dr, haut_lider=True), **(aug or {})})
    brauen(w, g, H, k, braue, bd, bw, bh, fein, braustoff)
    def malen(P, C, N, g):
        q = (P - C0) / k; x, y, z = q.T; ax_ = np.abs(x); n = S3.nz(P, 9, 9, 3); C = C * (1 + .045 * n)[:, None]; vorn = maske(z, .04, .12)
        C = misch(C, _farbe(wange, 1.25), wk * (.80 if fein else .85) * maske(np.hypot((ax_ - .118) / .062, (y + .052) / .044), 1.35, .0) * vorn); C = misch(C, wange, wk * .65 * maske(np.linalg.norm(q - [0, T[0], T[1]], axis=1), .046, .010)); C = misch(C, wange, wk * .7 * maske(ax_, .205, .245) * maske(z, .1, .02))
        C = misch(C, wange, wk * .35 * maske(np.hypot(x / .034, (y + .186) / .020), 1.3, .2) * vorn); C = C * (1 + .07 * maske(ax_, .030, .008) * maske(y, .0, .05) * vorn * maske(z, .19, .20))[:, None]
        C = C * (1 - .16 * maske(np.hypot(x / .030, (y + .141) / .0085), 1.4, .3) * vorn)[:, None]; C = misch(C, farbe_(haut, .72), .22 * maske(-y, .16, .24))
        for s in (1, -1):
            C = misch(C, farbe_(schatten, .45), .85 * maske(np.linalg.norm((q - [s * L[0] * nr, L[1] + .001, L[2] + .004]) * [1, 1.25, .7], axis=1), L[3] * 1.35 * nr, L[3] * .75 * nr)); C = misch(C, schatten, .22 * maske(np.abs(np.hypot((x - s * A[0] * nr * .75) / (A[3] * nr * 1.45), (y - A[1]) / (A[4] * nr * 1.35)) - 1), .30, .05) * maske(s * x, A[0] * nr * .9, A[0] * nr * 1.3) * vorn)
            d, e = _lid_ort(q, s, lm); nah = maske(np.linalg.norm(q - [s * ax, ay, az], axis=1), r * 1.5, r * 1.3) * vorn
            C = misch(C, lidc, (.70 if fein else .25) * maske(d, .017, .002) * maske(e, 2, 14) * nah); C = misch(C, schatten, (.34 if fein else .22) * maske(np.abs(d - .0105), .0045, .0010) * maske(e, 8, 20) * nah)   # Lidschatten und Lidfalte
            C = misch(C, schatten, .16 * maske(d, .022, .004) * maske(-e, 4, 16) * nah); C = misch(C, '#2a1418' if fein else schatten, (.85 if fein else .55) * maske(d, .0030, .0008) * maske(e, -2, 6) * nah); C = misch(C, misch(lin(haut)[None], '#c8605a', .45)[0], .65 * maske(d, .0030, .0010) * maske(-e, -2, 6) * nah)
        return muster(q, C, N) if muster else C
    g.malen.append(malen); w.fokus(H(0, -.015, .16)[:3], .25 * k, 2.0)
    if mund is not None: mund_bauen(w, g, H, k, haut, mund, lippe, mb, voll if voll is not None else (1.0 if fein else .62), fein)
    return g


farbe_ = _farbe


# ------------------------------------------------------------------ Lider in der Haut
def _mandel(s, m):
    """Mittellinie und Halbmesser der mandelförmigen Lidöffnung; s = Seite."""
    P = []
    for a, e, h in ((-60, -5, .10), (-46, 0, .30), (-24, 5.0, .505), (0, 7.5, .575), (24, 7.5, .535), (44, 6.0, .37), (61, 5.0, .10)):
        a_, e_ = np.radians(a), np.radians(e + m.get('schraeg', 0) * a / 60); q = V3(np.sin(a_) * np.cos(e_), np.sin(e_), np.cos(a_) * np.cos(e_)) * m['r'] * 1.075; g_ = np.radians(m['dr']); q = V3(q[0] * cos(g_) + q[2] * sin(g_), q[1], q[2] * cos(g_) - q[0] * sin(g_)); P.append((V3(s * (m['ax'] + q[0]), m['ay'] + q[1], m['az'] + q[2]), h * m['r']))
    return P
def _lid_ort(q, s, m):
    """Abstand zum Rand der Öffnung (in Kopfeinheiten) und Höhenwinkel am Auge in Grad."""
    L = _mandel(s, m); d = np.full(len(q), 9.0)
    for (a, ra), (b, rb) in zip(L[:-1], L[1:]): v = b - a; t = np.clip((q - a) @ v / (v @ v), 0, 1); d = np.minimum(d, np.linalg.norm(q - a - np.outer(t, v), axis=1) - ra - (rb - ra) * t)
    p = q - [s * m['ax'], m['ay'], m['az']]; return d, np.degrees(np.arctan2(p[:, 1], np.maximum(p[:, 2], 1e-3)))


# ------------------------------------------------------------------ Augen
def augen(w, H, k, ax, ay, az, r0, iris, lidc, offen=1.0, unterlid=None, leucht=.35, wimpern=False, schraeg=3.0, dreh_=0.0, rand='#2a1418', weiss='#fbf7f2', pup=.30, schlitz=1.0, haut_lider=False):
    """Zwei runde Augäpfel auf eigenen Knochen, bewegliches Oberlid als Kugelschale. haut_lider: Unterlid und Lidfalte stecken schon in der Haut."""
    r = r0 * k; W = w
    for s in (1, -1):
        w.knochen(f'Auge{s}', 'Head', H(s * ax, ay, az)); w.knochen(f'Lid{s}', 'Head', H(s * ax, ay, az)); g_ = np.radians(s * dreh_)
        c0 = V3(*H(s * ax, ay, az)); w.auge(f'Auge{s}', c0, r, (0, 0, 1), iris, '#0c0810', weiss, gross=.66, pup=pup * .92, schlitz=schlitz, glut=None); d = w.teile[-1]; mal = d['mal']; n0_ = len(w.teile) - 1
        d['mal'] = lambda P, N, C, mal=mal, c0=c0: _aug(mal(P, N, C), P, c0, r, lin(iris)); d['glut'] = (lambda P, N, C, c0=c0: lin(w.p['G'] if hasattr(w, 'p') else iris) * _iris(P, c0, r) * leucht * (.4 + 1.2 * C.mean(1, keepdims=True))) if leucht else None; d['rund'] = True
        R = r * 1.072 if haut_lider else r * 1.085
        def schale(u, v, oben=True, s=s, c0=c0, R=R, g_=g_):   # u quer über das Auge, v vom Rand nach hinten oben
            z = (u * 2 - 1) * np.radians(80); ab = np.clip(np.cos(z * 90 / 80), 0, 1) ** .85; aus = s * (u * 2 - 1); e0 = (np.radians(30 * offen + 8) * ab + np.radians(schraeg) * aus * ab + np.radians(5) * np.clip(aus, 0, 1) - np.radians(2)) if oben else (-np.radians(30) * ab + np.radians(5) * np.clip(aus, 0, 1) - np.radians(2)); e1 = np.radians(118 if oben else -100); e = e0 + (e1 - e0) * v; x = np.sin(z) * R; hh = np.cos(z) * R; zz = np.cos(e) * hh; return np.stack([c0[0] + x * cos(g_) + zz * sin(g_), c0[1] + np.sin(e) * hh, c0[2] - x * sin(g_) + zz * cos(g_)], -1)
        for oben in (True, False) if not haut_lider else (True,):
            kn = f'Lid{s}' if oben else 'Head'; lc = lidc if oben else unterlid or lidc; f = lambda u, v, oben=oben, schale=schale: schale(u, v, oben); m = flaeche(f, 26, 9, 'weiss', '#ffffff', dick=(.0036 if haut_lider else .0045) * k, minu=14, minv=5, streu=0)
            def lm(P, N, C, oben=oben, c0=c0, s=s, lc=lc, R=R, g_=g_):
                q = P - c0; q = np.stack([q[:, 0] * cos(g_) - q[:, 2] * sin(g_), q[:, 1], q[:, 0] * sin(g_) + q[:, 2] * cos(g_)], 1); e = np.arctan2(q[:, 1], q[:, 2]); z = np.arcsin(np.clip(q[:, 0] / R, -1, 1)); ab = np.clip(np.cos(z * 90 / 80), 0, 1) ** .85; C = C * lin(lc); e0 = np.radians(30 * offen + 8) * ab if oben else -np.radians(30) * ab; dd = np.abs(e - e0); C = misch(C, farbe_(lc, .62), (.42 if oben else .22) * maske(dd, .40, .10)); return C * (1 + .04 * S3.nz(P, 40, 5, 2))[:, None]
            w.teil(m, kn, lm); u = np.linspace(.03, .97, 27); L = f(u, 0 * u); w.teil(rohr(L, lambda t, oben=oben: (.0050 if oben else .0032) * k * (1.0 if wimpern else .80) * (.45 + .55 * np.sin(np.pi * np.clip(t, .02, .98)) ** .6), 6 / S.q, 'weiss', rand if oben else farbe_(lc, .60), streu=0), kn)
            if wimpern and oben:   # Wimpern: ein geschwungener Fächer mit ausgezogenen Spitzen
                n, m_ = 61, 5; t = np.linspace(0, 1, n); uu = .5 + s * (-.20 + .655 * t); K = f(uu, 0 * uu); au = norm(K - c0); oz = V3(s * .42, .80, .40); lg = (.0014 + .0046 * weich(t * 1.05) ** 1.5) * k; V = np.zeros((n, m_, 3))
                for i, v in enumerate(np.linspace(0, 1, m_)): V[:, i] = K + au * (.0012 * k) + (au * .55 * (1 - .5 * v) + norm(oz + au * .3) * (.35 + .75 * v) + np.outer(t, V3(s * .55, .05, -.30))) * (lg * v)[:, None]
                P_, N_, F_ = gitter(V); w.teil(netz_aus(P_, N_, F_) + netz_aus(P_ - N_ * .0004 * k, -N_, F_[:, ::-1]), kn, lambda P, N, C: lin('#1a0c12') * np.ones((len(P), 1)), rund=False); w.teile[-1]['uv'] = np.concatenate([insel(V) + [4.0 + s, 0], insel(V) + [4.0 + s, .5]])
                hz = M()   # einzelne geschwungene Wimpern, nach außen länger
                for j, t_ in enumerate(np.linspace(.30, .985, 9)):
                    p0 = K[int(round(t_ * (n - 1)))]; a0 = au[int(round(t_ * (n - 1)))]; ln = (.0062 + .0118 * weich((t_ - .25) / .72) ** 1.2) * (1.0 if j % 2 == 0 else .80) * k; r0_ = V3(s * (.10 + .75 * t_), 0, 0); c_ = [p0 + a0 * .0004 * k, p0 + (a0 * .80 + r0_ * .30 + V3(0, 1, 0) * .06) * ln * .40, p0 + (a0 * 1.02 + r0_ * .55 + V3(0, 1, 0) * .34) * ln * .75, p0 + (a0 * 1.00 + r0_ * .72 + V3(0, 1, 0) * .78) * ln]
                    hz = hz + rohr(spline(a3(c_), 3), lambda q, d_=(.0012 + .0007 * t_) * k: d_ * (1 - q ** 1.5 * .96), 5 / S.q, 'weiss', '#ffffff')
                w.teil(hz, kn, lambda P, N, C: lin('#1a0c12') * np.ones((len(P), 1)))
        for d_ in w.teile[n0_:]: d_['lupe'] = (c0, 1.5); d_['gesicht'] = True


def _winkel(P, c0): d = norm(P - c0); return np.arccos(np.clip(d[:, 2], -1, 1))
def _iris(P, c0, r): a = _winkel(P, c0); return (maske(a, .66, .55) * maske(a, .25, .34))[:, None]
def _aug(C, P, c0, r, ir=None):
    """Ringe der Iris schärfen, helle Sichel unten, Schatten unter dem Oberlid, feine Äderchen am Rand."""
    a = _winkel(P, c0); q = (P - c0) / r
    if ir is not None: b = np.arctan2(q[:, 1], q[:, 0]); C = C + np.clip(ir * 1.6 + .05, 0, 1) * (.55 * maske(a, .61, .48) * maske(a, .28, .42) * maske(-q[:, 1], .02, .42) * (.8 + .2 * np.sin(b * 34)))[:, None]
    C = misch(C, C * .24, .80 * maske(np.abs(a - .640), .060, .015)); C = C * (1 - .38 * maske(q[:, 1], .24, .66))[:, None]; return np.clip(misch(C, '#e8a8a0', .30 * maske(np.abs(q[:, 0]), .55, .95) * maske(a, .75, .9)), 0, 1)


# ------------------------------------------------------------------ Brauen
def brauen(w, g, H, k, c, bd, bw, bh, fein, stoff='halm'):
    """Geschwungene Braue mit Haarrillen, bei kräftigen Brauen dazu lange, spitz auslaufende Büschel."""
    C0 = w.C0; hell = _farbe(c, 1.22); dunk = _farbe(c, .70); hoehe = (.0088 if fein else .0098 if bd <= 1 else .0078) * (.45 + .55 * bd)
    for s in (1, -1):
        def mitte(t):
            X = (.032 if fein else .027) + (.112 if fein else .118) * t; Y = (.068 + bh * .35 + .0090 * (1 - ((t - .55) / .55) ** 2) - .002 * t ** 3 + (X - .085) * np.tan(-np.radians(bw * .22))) if fein else (.075 + bh * .75 + .013 * np.sin(np.pi * np.minimum(1, t * 1.04) ** 1.35) - .013 * t ** 2.2 + (X - .085) * np.tan(-np.radians(bw))); return np.stack([s * X, Y, .19 - .55 * X ** 2 * 4], -1)
        t = np.linspace(0, 1, 30); Q = np.array([H(*q)[:3] for q in mitte(t)]); Q, N = g.drauf(Q, .003, 12); T_ = norm(np.gradient(Q, axis=0)); O = norm(np.cross(N, T_)) * s; O = np.where((O[:, 1:2] < 0), -O, O)
        a = hoehe * k * ((.50 + .50 * weich(t / .34)) * weich(t / .07 + .30) ** .5 if fein else weich(t / .16 + .25) ** .7) * (1 - weich((t - .34) / .70)) ** (.62 if fein else .75) + .0007 * k; b = a * (.55 if fein else .72) + .0006 * k; m = 14; W = np.linspace(0, TAU, m, endpoint=False); V = np.zeros((len(t), m, 3))
        for i, q in enumerate(W): ri = 1 + (0 if stoff == 'metall' else .045 if fein else .16) * np.sin(q * 5 + t * 15) * weich(t * 5) * weich((1 - t) * 4); V[:, i] = Q + O * (np.cos(q) * a * ri)[:, None] + N * (np.sin(q) * b * ri + b * .35)[:, None]
        P_, N_, F_ = gitter(np.concatenate([V[:1] * 0 + Q[:1, None] + N[:1, None] * b[0] * .35, V, V[-1:] * 0 + Q[-1:, None]]), True); mi = Q.mean(0)
        fn = np.cross(P_[F_[:, 1]] - P_[F_[:, 0]], P_[F_[:, 2]] - P_[F_[:, 0]]); aus = np.einsum('ij,ij->i', fn, np.repeat(np.concatenate([Q[:1], Q, Q[-1:]]), m, 0)[F_[:, 0]] - P_[F_[:, 0]]).sum() > 0; F_, N_ = (F_[:, ::-1], -N_) if aus else (F_, N_)
        def mal(P, N, C, Q=Q, O=O, s=s, a=a):
            D = ((P[:, None] - Q[None]) ** 2).sum(-1); i = D.argmin(1); u = i / (len(Q) - 1) + ((P - Q[i]) * (Q[min(len(Q) - 1, 1)] - Q[0])).sum(1) * 0; v = ((P - Q[i]) * O[i]).sum(1) / k; st = S3.nz(np.stack([v * 900 + u * 42, u * 26 + v * 160, 0 * u], 1), 1.0, 7, 2); C = lin(c) * np.ones((len(P), 1)); C = misch(C, hell, .55 * maske(st, .15, .75)); return misch(C, dunk, .60 * maske(-st, .1, .7))
        w.teil(netz_aus(P_, N_, F_, stoff=stoff), f'Braue{s}', (lambda P, N, C: lin(c) * np.ones((len(P), 1))) if stoff == 'metall' else mal); w.teile[-1]['gesicht'] = True
        if bd > 1.0 and stoff != 'metall':
            from haar import haargruppe   # Büschel: spitze Locken, innen aufrecht, außen anliegend
            hg = haargruppe(w, 'braue'); hg.gesicht = True; nb = 17
            for j in range(nb):
                u = -.02 + .84 * j / (nb - 1); i = np.clip(u, 0, 1) * (len(t) - 1); q0 = np.array([np.interp(i, np.arange(len(t)), Q[:, e]) for e in range(3)]); n_ = N[int(i)]; tt, oo = T_[int(i)], O[int(i)]; h_ = np.interp(i, np.arange(len(t)), a); l = (.034 + .010 * ((j * 5) % 3)) * k * (.50 + .50 * bd) * (1 - .22 * u); auf = .62 * (1 - u) ** 1.6 - .20 * u + .16 * ((j * 2) % 3 - 1); d_ = norm(tt + oo * auf); q0 = q0 + oo * h_ * (.42 * ((j % 3) - 1)) + n_ * h_ * (.30 + .12 * (j % 2)); r_ = .0046 * k * (.45 + .55 * bd)
                hg.locke(f'Braue{s}', [(*(q0 - d_ * l * .20), r_ * .55), (*(q0 + d_ * l * .22 + n_ * .0022 * k * bd), r_), (*(q0 + d_ * l * .62 + n_ * .0020 * k), r_ * .82), (*(q0 + d_ * l * 1.02 - oo * l * .10 * u + n_ * .0004 * k), .0004)], (c, hell, _farbe(c, .84))[j % 3], flach=.72, seite=tuple(np.cross(n_, d_)), n=7, m=6, wurzel=.86, spitze=1.12)


# ------------------------------------------------------------------ Mund
def mund_bauen(w, g, H, k, haut, m_, lippe, mb, voll, fein, y0=-.110):
    """Lippen, Mundraum, Zähne und Zunge. Alles liegt geschlossen in der Haut; der Kiefer öffnet, die Winkel lächeln."""
    C0 = w.C0; B = .0545 * (.35 + .65 * mb); hoch = .46 * m_; hu, hl = .0052 + .0052 * voll, .0070 + .0062 * voll
    ym = lambda x: y0 + hoch * np.abs(x) ** 2.0 - .0020 * np.exp(-(x / .20) ** 2) + .0014 * np.exp(-((np.abs(x) - .42) / .22) ** 2)
    LU = lambda x: hu * np.clip(1 - np.abs(x) ** 2.3, 0, 1) ** .80 * (1 - .24 * np.exp(-(x / .13) ** 2)); LL = lambda x: hl * np.clip(1 - np.abs(x) ** 2.5, 0, 1) ** .70
    RX, RY = 1.60, .0315; rand_ = lambda x: RY * np.sqrt(np.clip(1 - (x / RX) ** 2, 0, 1))
    def tiefe(x, y):   # Haut von vorn treffen
        P = np.stack([x, y, np.full_like(x, .24)], -1).reshape(-1, 3) * k + C0; z = P[:, 2]
        for _ in range(26): P[:, 2] -= np.clip(g.f(P), -.02, .02) * .8
        return P
    w.knochen('Mund', 'Head', tiefe(np.array([0.]), np.array([y0 + hu * .6]))[0])
    for s in (1, -1): w.knochen(f'Winkel{s}', 'Head', tiefe(np.array([s * B]), np.array([ym(np.array(1.0))]))[0])
    nx = 51; e_ = np.linspace(-1, 1, nx - 2); X = 1.590 * (e_ * .62 + .38 * np.sign(e_) * np.abs(e_) ** 2.4); X = np.sort(np.r_[X, -1.54, 1.54])   # dichter in der Mitte und an den Winkeln
    av = np.array([0, .10, .26, .48, .72, .92, 1.0]); bv = np.array([.16, .36, .66, 1.0]); teile = {}
    zm = (tiefe(X * B, ym(X))[:, 2] - C0[2]) / k
    for seite in (1, -1):
        L = LU(X) if seite > 0 else LL(X); D = rand_(X); hb = np.maximum(L, .30 * D); nm = np.clip(1 - np.abs(X) ** 2.6, 0, 1); au = np.concatenate([hb[:, None] * av, hb[:, None] + (D - hb)[:, None] * bv], 1); Y = ym(X)[:, None] + seite * au; XX = (X * B)[:, None] * np.ones_like(Y)
        P = tiefe(XX.ravel(), Y.ravel()); Nh = g.grad(P, .004 * k); P = P.reshape(*XX.shape, 3); Nh = Nh.reshape(P.shape); t = au / np.maximum(L, 1e-4)[:, None]; innen = np.clip(t, 0, 1)
        wulst = np.sin(np.pi * np.clip(innen * (.88 if seite > 0 else .92) + .06, 0, 1) ** (.85 if seite > 0 else .75)); h = (.0046 if seite > 0 else .0056) * (.55 + .45 * voll) * wulst * nm[:, None] ** .8 * (t < 1.0) + 0
        kante = .0011 * (.5 + .5 * voll) * np.exp(-((au - L[:, None]) / .0022) ** 2) * nm[:, None]; tal = -.0042 * np.exp(-(au / .0021) ** 2) * weich((1.12 - np.abs(X)) / .16)[:, None]; grube = -.0026 * np.exp(-((np.abs(X)[:, None] - 1.04) / .11) ** 2 - (au / .0075) ** 2); aus = .0009 * weich((np.hypot(X[:, None] / RX, au / RY) - .55) / .35) - .0034 * weich((np.abs(X)[:, None] - 1.545) / .045)   # am Rand einen Hauch über der Haut, sonst flimmert die Naht
        kinnf = -.0022 * np.exp(-((au - L[:, None] - .0085) / .0060) ** 2) * nm[:, None] if seite < 0 else 0
        P = P + Nh * ((h + kante + tal + grube + aus + kinnf) * k)[..., None]
        if seite < 0: P[:, 0] += np.stack([0 * X, .0015 + 0 * X, -.0016 + 0 * X], 1) * (weich((1.0 - np.abs(X)) / .10) * k)[:, None]   # Unterlippe schiebt sich hinter die Oberlippe: geschlossen heißt dicht
        # Mundraum: hinter der Lippe hoch und nach hinten, Ober- und Unterhälfte treffen sich hinten
        pfad = ((.0008, -.0050), (.0060, -.0085), (.0150, -.0125), (.0240, -.0200), (.0250, -.0330), (.0170, -.0460), (.0000, -.0520)); I = np.zeros((nx, len(pfad), 3)); eng = np.clip(np.abs(X), 0, 1.0)
        for j, (dy, dz) in enumerate(pfad): f_ = np.clip(1 - eng ** 3, .0, 1); I[:, j] = P[:, 0] + np.stack([-np.sign(X) * np.abs(X) * B * (.04 * j), seite * dy * f_ + 0 * X, dz * (.62 + .38 * f_)], -1) * k
        mitte_ = np.stack([0 * X, 0 * X + y0 * k + C0[1], 0 * X], -1)[:, None]; aus_ = P[:, -1:] - mitte_; aus_[..., 2] = 0; P = np.concatenate([P, P[:, -1:] + (norm(aus_ + 1e-9) * (.0020 + .0016 * weich((np.abs(X) - 1.35) / .2))[:, None, None] - Nh[:, -1:] * .0058) * k], 1); Nh = np.concatenate([Nh, Nh[:, -1:]], 1); ra_ = None   # schmale Schürze unter der Naht
        G = np.concatenate([I[:, ::-1], P], 1); V, N, F = gitter(G); ni = len(pfad); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]).sum(0)
        if fn[2] * 1 < 0: F, N = F[:, ::-1], -N
        N = N.reshape(G.shape); ra = np.ones((nx, G.shape[1] - ni, 1)); ra[:, :-1] = weich((np.hypot(X[:, None] / RX, au / RY) - .66) / .28)[..., None]; N[:, ni:] = norm(N[:, ni:] * (1 - ra) + Nh * ra); teile[seite] = (G, N, F, ni)
    # An den Winkeln außen teilen sich Ober- und Unterhälfte Lage und Normale
    GU, GL = teile[1][0], teile[-1][0]; ni = teile[1][3]; m = np.abs(X) > .98; mi = (GU[m, ni] + GL[m, ni]) / 2; GU[m, ni] = GL[m, ni] = mi; nn = norm(teile[1][1][m, ni] + teile[-1][1][m, ni]); teile[1][1][m, ni] = teile[-1][1][m, ni] = nn
    gew = gewichte_mund(w, k, B, ym)
    def farbe_mund(seite):
        def f(P, N, C):
            q = (P - C0) / k; x = q[:, 0] / B; y = q[:, 1]; d = (y - ym(x)) * seite; L = LU(np.clip(x, -1, 1)) if seite > 0 else LL(np.clip(x, -1, 1)); import wesen
            C = lin(haut) * wesen.oberflaeche(g, P, w.gr)[1]
            for fn in g.malen: C = fn(P, C, N, g)
            ma = maske(d - L, .0011, -.0011) * maske(np.abs(x), 1.03, .97); st = S3.nz(np.stack([q[:, 0] * 520, y * 90, 0 * x], 1), 1.0, 5, 2); li = lin(lippe) * (1 + .10 * st)[:, None] * (1.0 if seite > 0 else 1.16); li = li * (1 - .42 * maske(d, .0030, .0002))[:, None]
            li = li + (.10 * voll * maske(np.hypot(x / .42, (d / np.maximum(L, 1e-4) - .50) / .28), 1, .1))[:, None] * (.6 + .4 * lin(lippe)); C = misch(C, 0 * C + li, (.92 if fein else .62) * ma)
            C = misch(C, _farbe(lippe, .30), .80 * maske(d, .0013, .0002) * maske(np.abs(x), 1.10, 1.0)); C = misch(C, _farbe(lippe, .5), .40 * maske(np.hypot((np.abs(x) - 1.04) * B / .0055, d / .0055), 1.2, .2))
            return C
        return f
    def raum(P, N, C): q = (P - C0) / k; tief = zm_an(q[:, 0]) - q[:, 2]; aussen = maske(np.abs(q[:, 0]) / B, .97, 1.03); return misch(misch(misch(np.tile(lin(_farbe(lippe, .62)), (len(P), 1)), '#7a2230', maske(tief, .003, .012)), '#260810', maske(tief, .012, .044)), haut, aussen)
    zm_an = lambda x: np.interp(x, X * B, zm)
    for seite in (1, -1):
        G, N, F, ni = teile[seite]; mm = G.shape[1]; sp = F % mm; innen = sp.min(1) < ni; Gu, Gi = np.zeros((nx, mm, 2)), np.zeros((nx, mm, 2)); la = np.concatenate([np.zeros((nx, 1)), np.cumsum(np.linalg.norm(np.diff(G, axis=1), axis=-1), 1)], 1); la = la - la[:, ni:ni + 1]; Gu[..., 0] = Gi[..., 0] = (X * B * k * 1.12)[:, None]; Gu[..., 1] = Gi[..., 1] = la * seite; gw = lambda P, seite=seite: gew(P, seite, zm_an)
        w.teil(netz_aus(G.reshape(-1, 3), N.reshape(-1, 3), F[~innen]), gw, farbe_mund(seite)); w.teile[-1].update(gesicht=True, mundnetz=True, uv=Gu.reshape(-1, 2) + [2.0, seite * .5])
        lw = gw(G[:, ni]); rf = 1 - weich((np.arange(mm) - .0) / (ni - 1.0)); R_ = {b: (np.outer(v, 1 - rf) + rf[None] * {'Head': .62, 'Kiefer': .38}.get(b, 0) * np.ones((nx, 1))).ravel() for b, v in lw.items()}
        def rgew(P, baum=cKDTree(G.reshape(-1, 3)), R_=R_): d, i = baum.query(P, k=2); g_ = 1 / (d + 1e-6); g_ /= g_.sum(1, keepdims=True); return {b: (v[i] * g_).sum(1) for b, v in R_.items()}
        Gr = G.copy(); Gr[:, ni + 1] = G[:, ni + 1] - N[:, ni + 1] * .0007 * k   # der Mundraum reicht eine Reihe unter die Lippe, damit an der Lippenkante nichts durchblitzt
        w.teil(netz_aus(Gr.reshape(-1, 3), N.reshape(-1, 3), F[(sp.min(1) < ni + 1) & (np.abs(X[F // mm]).max(1) < 1.12)]), rgew, raum); w.teile[-1].update(gesicht=True, raumnetz=True, uv=Gi.reshape(-1, 2) + [3.0, seite * .5])
    # Zähne und Zunge
    for seite, kn, c in ((1, 'Head', '#fff9ee'), (-1, 'Kiefer', '#f2e8da')):
        n = 41; x = np.linspace(-1, 1, n) * (.74 if seite > 0 else .62); xs = np.linspace(-1, 1, n); z = zm_an(x * B) - .0095 - .016 * np.abs(x) ** 2.2; za = np.abs(np.sin(x / (.74 if seite > 0 else .62) * np.pi * 4)) ** .35; y1 = ym(x) + (.0085 if seite > 0 else -.0150); y2 = ym(x) * .55 + y0 * .45 + (-.0030 - .0012 * za if seite > 0 else -.0050 + .0008 * za); y2 = y1 + (y2 - y1) * (1 - .80 * np.abs(xs) ** 5); V = np.zeros((n, 5, 3))
        for i, v in enumerate((0, .4, .8, 1, 1.0)): V[:, i] = np.stack([x * B, y1 + (y2 - y1) * v, z + .0016 * np.sin(np.pi * min(v, .5)) * za - (.0045 if i == 4 else 0)], -1) * k + C0
        P_, N_, F_ = gitter(V); f_ = np.cross(P_[F_[:, 1]] - P_[F_[:, 0]], P_[F_[:, 2]] - P_[F_[:, 0]]).sum(0)[2] < 0; F_, N_ = (F_[:, ::-1], -N_) if f_ else (F_, N_)
        w.teil(netz_aus(P_, N_, F_), kn, lambda P, N, C, c=c, za_=seite: (lambda q: misch(lin(c) * np.ones((len(P), 1)), '#c89a88', .55 * maske(np.abs(np.sin(q[:, 0] / B / (.74 if za_ > 0 else .62) * np.pi * 4)), .30, .06)) * (1 - .30 * maske(np.abs(q[:, 0]) / B, .35, .74))[:, None])((P - C0) / k)); w.teile[-1]['gesicht'] = w.teile[-1]['zahn'] = True
    zu = V3(*H(0, y0 - .0060, float(zm_an(np.array([0.]))[0]) - .0320)[:3]); w.teil(kugelteil(zu, (.60 * B * k, .0095 * k, .0205 * k), '#e8707a', 14, 'weiss'), 'Kiefer', lambda P, N, C: C * (1 - .30 * maske(np.abs(P[:, 0] - C0[0]) / k, .0030, .0004) + .06 * S3.nz(P, 70, 3, 2))[:, None]); w.teile[-1]['gesicht'] = w.teile[-1]['zahn'] = True
    ort = lambda q: np.stack([q[:, 0] / (RX * B), (q[:, 1] - ym(np.clip(q[:, 0] / B, -RX, RX))) / RY], 1)
    RL = 1.52 / RX   # das Loch in der Haut endet vor den Spitzen des Mundnetzes; die Spitzen tauchen in die Haut ein
    g.frei = lambda v: (lambda q: (np.linalg.norm(ort(q) / [RL, 1], axis=1) < 1) & (q[:, 2] > .08))((v - C0) / k)
    def schnapp(v):
        q = (v - C0) / k; o = ort(q) / [RL, 1]; o = o / np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-6); x = o[:, 0] * RL * RX * B; return tiefe(x, ym(np.clip(x / B, -RX, RX)) + o[:, 1] * RY)
    g.schnapp = schnapp
    def wfn(P, W, kn):
        i = [j for j, b in enumerate(kn) if b == getattr(w, 'rumpf', 'Body')]; q = (P - C0) / k; hals = np.clip(W[:, i].sum(1) / W.sum(1), 0, 1) * weich((-q[:, 1] - .12) / .10) * weich((.10 - q[:, 2]) / .08) if i else 0 * q[:, 0]
        D = gew(P, 0, None); return np.stack([hals] + [D[b] * (1 - hals) for b in D], 1), [getattr(w, 'rumpf', 'Body')] + list(D)
    g.wfn = wfn
    def aofix(P, PG, A):
        """Unter dem Rand des Mundnetzes liegt Haut: beide bekommen den Schatten der freien Haut ringsum."""
        gi = w.gl.index(g); mt = [1000 + i for i, p in enumerate(w.teile) if p.get('mundnetz')]; q = (P - C0) / k; e = np.linalg.norm(ort(q), axis=1); vorn = q[:, 2] > .08; hg = PG == gi; mn = np.isin(PG, mt); ring = hg & vorn & (e > 1.12) & (e < 1.8); A = A.copy(); A[hg | mn] = 1 - (1 - A[hg | mn]) * .62; zu = np.isin(PG, [1000 + i for i, p in enumerate(w.teile) if p.get('zahn')]); A[zu] = .72 + .28 * A[zu]; ra = np.isin(PG, [1000 + i for i, p in enumerate(w.teile) if p.get('raumnetz')]) & (np.abs(q[:, 0]) > .98 * B); A[ra] = .9
        if ring.sum() < 8: return A
        ziel = np.where(vorn & ((hg & (e <= 1.12)) | (mn & ((e > .45) | (np.abs(q[:, 0]) > .97 * B)))))[0]; d, i = cKDTree(P[ring]).query(P[ziel], k=min(16, int(ring.sum()))); g_ = 1 / (d + .002 * k) ** 1.5; neu = (A[ring][i] * g_).sum(1) / g_.sum(1); m = np.where(PG[ziel] == gi, 1.0, np.maximum(weich((e[ziel] - .48) / .30), weich((np.abs(q[ziel, 0]) / B - .97) / .09))); A[ziel] = A[ziel] * (1 - m) + neu * m; return A
    w.aofix = aofix


def gewichte_mund(w, k, B, ym):
    """Gewichte rund um den Mund: seite 1 Oberlippe, -1 Unterlippe, 0 Haut (Seite ergibt sich aus der Lage)."""
    C0 = w.C0
    def f(P, seite, zm_an):
        q = (P - C0) / k; x, y, z = q.T; u = np.abs(x) / B; c = weich((u - .66) / .34); d = y - ym(np.clip(u, 0, 1.6)); s = np.where(d >= 0, 1, -1) if seite == 0 else np.full(len(x), seite); a = np.maximum(d * s, 0)
        kw = np.where(s > 0, .5 * c * (1 - weich(a / .042)), 1 - .5 * c * (1 - weich(a / .030))); kw = kw * weich((z + .045) / .12)
        if zm_an is not None: tief = weich((zm_an(x) - z - .016) / .030); kw = kw * (1 - tief) + .38 * tief
        else: tief = 0
        W = {}; mund = 0
        for e in (1, -1): dx = (x - e * B * 1.02) * e; r2 = (dx / np.where(dx < 0, .0175 * B / .0545, .027)) ** 2 + ((y - ym(1.0)) / .023) ** 2; W[f'Winkel{e}'] = np.clip(.86 * np.exp(-r2) + .30 * np.exp(-((x - e * .098) / .040) ** 2 - ((y + .062) / .034) ** 2) * weich((z - .05) / .05), 0, .9) * (1 - tief)
        rest = 1 - W['Winkel1'] - W['Winkel-1']; mund = np.where(s > 0, .75, 0) * (1 - weich((u - .80) / .16)) * np.exp(-(x / (.62 * B)) ** 2 - (a / .014) ** 2) * weich((z - .10) / .05) * (1 - tief); W['Mund'] = rest * mund; W['Kiefer'] = rest * (1 - mund) * kw; W['Head'] = rest * (1 - mund) * (1 - kw); return W
    return f

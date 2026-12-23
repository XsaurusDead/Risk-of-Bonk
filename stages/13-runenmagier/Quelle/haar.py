"""Haare und Bärte aus geschwungenen Locken: jede Locke ist ein glatter, spitz auslaufender Schlauch mit Haarrillen.
Alle Locken einer Haargruppe werden ein Netz. Die Texturkoordinaten laufen längs und quer zum Haar, daraus rechnet der Bäcker feine Rillen (Farbe und Relief)."""
from wteile import *
from wesen import V3
import sdfn as S3
TAU = 2 * np.pi; sin, cos = np.sin, np.cos
weich = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1))


def bahnkurve(L, n):
    """Weiche Kurve (Catmull-Rom, nach Sehnenlänge) durch die Punkte (x, y, z, r), gleichmäßig auf n Punkte verteilt; dazu der Anteil der Stützstellen."""
    P = np.asarray(L, float); d = np.sqrt(np.maximum(np.linalg.norm(np.diff(P[:, :3], axis=0), axis=1), 1e-6)); t = np.r_[0, np.cumsum(d)]; Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); tt = np.r_[t[0] - d[0], t, t[-1] + d[-1]]; u = np.linspace(0, t[-1], 12 * len(P)); i = np.clip(np.searchsorted(t, u, 'right') - 1, 0, len(P) - 2)
    t0, t1, t2, t3 = (tt[i + j][:, None] for j in range(4)); p0, p1, p2, p3 = (Q[i + j] for j in range(4)); u_ = u[:, None]; f = lambda a, b, x, y: (b - u_) / (b - a) * x + (u_ - a) / (b - a) * y
    A1, A2, A3 = f(t0, t1, p0, p1), f(t1, t2, p1, p2), f(t2, t3, p2, p3); K = f(t1, t2, f(t0, t2, A1, A2), f(t1, t3, A2, A3)); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(K[:, :3], axis=0), axis=1))]; z = np.linspace(0, s[-1], n); o = np.stack([np.interp(z, s, K[:, j]) for j in range(P.shape[1])], 1); return o, np.interp(z, s, u) / t[-1], t / t[-1], s[-1]


class Haar:
    """Sammelt Locken; verhält sich nach außen wie eine Gruppe (malen, glut, kette)."""
    def __init__(h, w, name, slot=1): h.w, h.name, h.V, h.N, h.U, h.C, h.F, h.W, h.n, h.malen, h.glut, h.kn, h.rng, h.zahl, h.slot = w, name, [], [], [], [], [], [], 0, [], None, [], np.random.default_rng(len(name) * 7 + 3), 0, slot; h.stuecke = []
    def _bone(h, b):
        if b not in h.kn: h.kn.append(b)
        return h.kn.index(b)
    def netz(h, P, U, C, W, zu=True):
        """P n × m × 3 (Rundung in der zweiten Richtung, erste und letzte Spalte gleich), W je Zeile {Knochen: Gewicht}."""
        n, m = P.shape[:2]; I = np.arange(n * m).reshape(n, m) + h.n; a, b, c, d = I[:-1, :-1].ravel(), I[1:, :-1].ravel(), I[1:, 1:].ravel(), I[:-1, 1:].ravel(); F = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]); V = P.reshape(-1, 3); f = F - h.n; fn = np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]]); N = np.zeros_like(V); [np.add.at(N, f[:, i], fn) for i in range(3)]; N = N.reshape(n, m, 3)
        if zu: N[:, 0] = N[:, -1] = N[:, 0] + N[:, -1]
        mi = P.mean(1, keepdims=True); um = ((P - mi) * N).sum() < 0
        if not hasattr(h, 'wenden'): h.wenden = []
        h.wenden.append(bool(um))
        if um: F, N = F[:, ::-1], -N
        N[0] = norm(P[0] - P[min(2, n - 1)].mean(0) + 1e-9) if n > 3 else N[0]; N[-1] = norm(P[-1] - P[-min(3, n)].mean(0) + 1e-9) if n > 3 else N[-1]
        h.stuecke.append((n, m, h.n, getattr(h, 'zart', False))); h.V.append(V); N = norm(N.reshape(-1, 3) + 1e-12); fo = getattr(h, 'form', None); N = norm(N * (1 - fo[1]) + fo[0](V) * fo[1]) if fo else N; h.N.append(N); h.U.append(U.reshape(-1, 2)); h.C.append(C.reshape(-1, 3)); h.F.append(F); h.W.append((np.repeat(np.arange(n), m), W)); h.n += n * m; h.zahl += 1; return h
    def locke(h, kn, L, c, flach=.62, seite=(1, 0, 0), sx=1.0, welle=.0, dreh=0.0, n=None, m=None, wurzel=.72, spitze=1.10, streu=.07, rillen=3):
        L = [tuple(map(float, p)) for p in L]; q, t, tk, l = bahnkurve(L, n or int(np.clip(round(l_(L) / .048) + 4, 6, 14))); K, r = q[:, :3], np.maximum(q[:, 3], .0004); n = len(K); rm = r.max(); m = m or int(np.clip(round(rm / .0050) + 3, 5, 9)); T = norm(np.gradient(K, axis=0)); S_ = V3(*seite); S_ = S_ - T * (T @ S_)[:, None]; S_ = norm(S_ + 1e-9); O = np.cross(T, S_); rg = h.rng; x = np.linspace(0, 1, n)
        if welle: ph = rg.uniform(0, TAU); K = K + (S_ * np.sin(x * TAU * 1.1 + ph)[:, None] + O * .6 * np.cos(x * TAU * .9 + ph)[:, None]) * (welle * rm * weich(x * 2.5))[:, None]
        for e, R_, xm in getattr(h.w, 'ohren', ()):   # Haar legt sich hinter die Ohren, statt quer über sie zu laufen
            q_ = K - h.w.C0; s_ = np.sign(e[0]); d_ = np.linalg.norm((q_ - e) / R_, axis=1); g_ = weich((1.45 - d_) / .55); zu = np.maximum(q_[:, 0] * s_ - (xm - r), 0) * g_; K = K - np.outer(zu, (s_, 0, 0)); K[:, 2] -= .35 * zu
        a = np.radians(dreh) * (x - .3) + rg.uniform(-.15, .15); S_, O = S_ * cos(a)[:, None] + O * sin(a)[:, None], O * cos(a)[:, None] - S_ * sin(a)[:, None]; w_ = np.linspace(0, TAU, m + 1) - np.pi / 2; w_[-1] = w_[0] + TAU; p1 = rg.uniform(0, TAU); prof = 1 + .075 * np.cos(rillen * w_ + p1) + .04 * np.cos((2 * rillen + 1) * w_ + 2 * p1); prof[-1] = prof[0]
        P = K[:, None] + S_[:, None] * (np.cos(w_) * prof)[None, :, None] * (r * sx)[:, None, None] + O[:, None] * (np.sin(w_) * prof)[None, :, None] * (r * flach)[:, None, None]; P[0] = K[0]; P[-1] = K[-1]; P[:, -1] = P[:, 0]
        U = np.stack([np.repeat((x * l)[:, None], m + 1, 1) + 1.7 * h.zahl, np.repeat(((w_ + np.pi / 2) * rm * .85)[None], n, 0) + .37 * h.zahl], -1); f = 1 + rg.uniform(-streu, streu); C = lin(c) if isinstance(c, str) else np.asarray(c, float); C = C[None] * (f * (wurzel + (1 - wurzel) * weich(x / .30)) * (1 + (spitze - 1) * weich((x - .55) / .45)))[:, None]; C = np.repeat(C[:, None], m + 1, 1) * (1 + .10 * np.sin(w_))[None, :, None]
        return h.netz(P, U, np.clip(C, 0, 1.4), h._zeilen(kn, len(L) - 1, t, tk))
    def leicht(h, neu):
        """Dreiecke der leichten Fassung: jede Locke behält ihre Form mit weniger Ringen und Kanten, lose Einzelsträhnen fallen weg. neu = Nummer der Ecke nach dem Abwickeln (-1: gibt es nicht mehr)."""
        F = []
        for wende, (n, m, o, zart) in zip(h.wenden, h.stuecke):
            if zart: continue
            z = np.unique(np.round(np.linspace(0, n - 1, max(4, int(np.ceil(n * .46))) if n < 20 else n // 2)).astype(int)); s = np.unique(np.round(np.linspace(0, m - 1, (4 if m < 7 else 5) if m < 14 else 12)).astype(int)); I = neu[o + z[:, None] * m + s[None]]
            for r in range(len(z)):   # Spitzen: fehlende Ecken durch irgendeine Ecke derselben Reihe ersetzen
                if (I[r] < 0).any(): v = neu[o + z[r] * m + np.arange(m)]; v = v[v >= 0]; I[r] = np.where(I[r] < 0, v[0] if len(v) else -1, I[r])
            a, b, c, d = I[:-1, :-1].ravel(), I[1:, :-1].ravel(), I[1:, 1:].ravel(), I[:-1, 1:].ravel(); f = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]); f = f[:, ::-1] if wende else f; F.append(f[(f >= 0).all(1) & (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])])
        return np.concatenate(F) if F else np.zeros((0, 3), int)
    def _zeilen(h, kn, ns, t, tk):
        kn = [kn] * ns if isinstance(kn, str) else [kn[min(i, len(kn) - 1)] for i in range(ns)]; mi = (tk[:-1] + tk[1:]) / 2; j = np.interp(t, mi, np.arange(ns)); a = np.floor(j).astype(int); b = np.minimum(a + 1, ns - 1); g = weich(j - a); W = []
        for i in range(len(t)): d = {}; d[h._bone(kn[a[i]])] = 1 - g[i]; e = h._bone(kn[b[i]]); d[e] = d.get(e, 0) + g[i]; W.append(d)
        return W
    def kette(h, kn, L, c='#ffffff', k=None, sx=1.0, sy=.75, seite=(1, 0, 0), op=0, zieh=1.0): return h.locke(kn, L, c, flach=sy, sx=sx, seite=seite, wurzel=.9)
    def kappe(h, mitte, r, c, kn='Head', n=22, m=26):
        """Haarboden: dunkle Schale unter den Locken."""
        a = np.linspace(0, np.pi, n)[:, None]; b = np.linspace(0, TAU, m); P = np.stack([np.sin(a) * np.sin(b), np.cos(a) * np.ones_like(b), np.sin(a) * np.cos(b)], -1) * V3(*r) + V3(*mitte); P[:, -1] = P[:, 0]; U = np.stack([a * r[1] * np.ones_like(b), b * r[0] * np.ones_like(a) * .8], -1); return h.netz(P, U + 1.7 * h.zahl, np.tile(lin(c) * .8, (n, m, 1)), [{h._bone(kn): 1.0}] * n)
    def fertig(h):
        """Als ein Teil an die Figur hängen (einmal, kurz vor dem Netz)."""
        if not h.V or getattr(h, 'ab', False): return
        h.ab = True; V, N, U, C, F = map(np.concatenate, (h.V, h.N, h.U, h.C, h.F)); W = np.zeros((len(V), len(h.kn)), np.float32); o = 0
        for z, G in h.W:
            R = np.zeros((len(G), len(h.kn)), np.float32)
            for i, d in enumerate(G):
                for b, g in d.items(): R[i, b] += g
            W[o:o + len(z)] = R[z]; o += len(z)
        from scipy.spatial import cKDTree; baum = cKDTree(V)
        def gew(P): d, i = baum.query(P, k=3); g = 1 / (d + 1e-5) ** 2; g /= g.sum(1, keepdims=True); X = (W[i] * g[..., None]).sum(1); return {b: X[:, j] for j, b in enumerate(h.kn)}
        h.w.teile.append(dict(m=M(V, N, U, C, np.zeros(len(V)), F), kn=gew, mal=None, glut=None, unter=None, anker=None, weich=False, matt=1.0, rund=True, slot=h.slot, haar=h, uv=U, gesicht=getattr(h, 'gesicht', False)))
    def backen(h, P, N, U, C, T, B):
        """Farbe, Normale und Glut je Bildpunkt; U = Meter längs und quer, T und B die Richtungen dazu."""
        k = 1.0 / h.w.gr * 2.1; f1, f2 = 130 * k, 330 * k
        def hoehe(a, b): return .62 * S3.nz(np.stack([a * 2.6 * k, b * f1, 0 * a], 1), 1.0, 5, 2) + .38 * S3.nz(np.stack([a * 6 * k, b * f2, 0 * a + 3.1], 1), 1.0, 9, 1)
        a, b = U.T; q = hoehe(a, b); e = .0006; db = (hoehe(a, b + e) - hoehe(a, b - e)) / (2 * e); da = (hoehe(a + e * 6, b) - hoehe(a - e * 6, b)) / (12 * e); amp = .0014; ND = norm(N - np.clip(amp * db, -.75, .75)[:, None] * B - np.clip(amp * da, -.3, .3)[:, None] * T)
        gl = weich((N[:, 1] - .05) / .5) * weich((.95 - N[:, 1]) / .4); C = C * (1 + .24 * q + .13 * gl)[:, None]; C = C + (.035 * gl * np.clip(q + .3, 0, 1))[:, None]
        for fn in h.malen: C = fn(P, C, N, h)
        return np.clip(C, 0, 1.2), ND, (h.glut(P, C, N, h) if h.glut else None)


def l_(L): P = np.asarray(L, float)[:, :3]; return np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
def haargruppe(w, name='haar'):
    if not hasattr(w, 'haare'): w.haare = {}
    if name not in w.haare: w.haare[name] = Haar(w, name)
    return w.haare[name]
def feine(h, kn, L, c, zahl=2, dick=.17, aus=.55, seite=(1, 0, 0)):
    """Lose Einzelsträhnen neben einer Locke."""
    L = np.asarray(L, float); s = norm(V3(*seite)); T = norm(L[-1, :3] - L[0, :3]); o = norm(np.cross(T, s)); rg = h.rng
    for _ in range(zahl): a, b = rg.uniform(-.95, .95), rg.uniform(-1, 1); Q = L.copy(); f = np.linspace(0, 1, len(L))[:, None]; Q[:, :3] += (s * a * 1.1 + o * (.30 + .5 * abs(b)) * np.sign(b)) * L[:, 3:4] * (aus + .5 * f) + s * a * .012 * f; Q[:, 3] = np.maximum(L[:, 3] * dick, .0016); Q[-1, 3] = .0005; h.zart = True; h.locke(kn, Q, c, flach=.8, seite=seite, n=8, m=4, wurzel=.9, spitze=1.2); h.zart = False


def zopf(h, kn, L, r, c, c2):
    """Geflochtener Zopf: drei Stränge, die sich abwechselnd überkreuzen; dünner zum Ende."""
    q, t, tk, l = bahnkurve([(*p[:3], 1.0) for p in L], 200); K = q[:, :3]; T = norm(np.gradient(K, axis=0)); S_ = V3(1, 0, 0); S_ = norm(S_ - T * (T @ S_)[:, None]); O = np.cross(T, S_); n = int(np.clip(l / (r * .34), 20, 78)); g = max(1, round(l / (r * 4.6))); i = np.linspace(0, 199, n).astype(int); x = t[i]; dk = r * (weich(x / .05 + .35)) * (1 - .42 * weich((x - .45) / .55)); ns = len(L) - 1
    for j in range(3):
        ph = x * TAU * g + j * TAU / 3; A = K[i] + S_[i] * (np.sin(ph) * dk * .62)[:, None] + O[i] * (np.sin(2 * ph) * dk * .36)[:, None]; T2 = norm(np.gradient(A, axis=0)); S2 = norm(S_[i] - T2 * (T2 * S_[i]).sum(1, keepdims=True)); O2 = np.cross(T2, S2); m = 9; w_ = np.linspace(0, TAU, m + 1); prof = 1 + .06 * np.cos(3 * w_ + j); rr = dk * .60; P = A[:, None] + S2[:, None] * (np.cos(w_) * prof)[None, :, None] * rr[:, None, None] * 1.05 + O2[:, None] * (np.sin(w_) * prof)[None, :, None] * rr[:, None, None] * .80; P[0] = A[0]; P[-1] = A[-1]; P[:, -1] = P[:, 0]
        U = np.stack([np.repeat((x * l)[:, None], m + 1, 1) + 1.7 * h.zahl, np.repeat((w_ * r * .55)[None], n, 0) + .37 * h.zahl], -1); C = np.tile((lin(c) if j else lin(c) * .6 + lin(c2) * .4), (n, m + 1, 1)) * (.80 + .28 * (np.sin(2 * ph) * .5 + .5))[:, None, None]; h.netz(P, U, C, h._zeilen(kn, ns, x, tk))
    return h


def pelzkragen(w, c='#f4f4fc', c1='#d8dcf0', R=1.0, l=1.0, kn='Body', n=26):
    """Flauschiger Pelzkragen: Fellwulst, darauf fünf Lagen Haarbüschel, die der Rundung nach außen und unten folgen und spitz abstehen.
    Das Licht folgt dem Wulst statt jedem Büschel (weiche Normalen), so wirkt der Pelz weich und nicht wie Nudeln."""
    f = w.g('pelz', 'fell', anteil=.35, vox=.010, k=.03, amp=.7, mass=.6, saum=.15); yk = w.P['Head'][1]; b = w.breit; rm = .150 * R; a_, b_ = .034 * (.6 + .4 * l), .032 * (.6 + .4 * l); y0 = .004; aus = lambda a: V3(np.sin(a) * 1.10 * b, 0, np.cos(a) * b)
    f.kette(kn, [(*(aus(a) * rm + V3(0, yk + y0, 0)), min(a_, b_) * .86) for a in np.linspace(0, TAU, 25)], np.asarray(lin(c1)) * .80)
    h = haargruppe(w, 'pelz'); rg = np.random.default_rng(4); L0, L1 = np.asarray(lin(c)), np.asarray(lin(c1)); h.matt_ao = .45
    def form(P):   # Normale des Wulstes
        q = P - V3(0, yk + y0, 0); a = np.arctan2(q[:, 0] / (1.10 * b), q[:, 2] / b); m = np.stack([np.sin(a) * 1.10 * b, 0 * a, np.cos(a) * b], 1) * rm; d = (q - m) / [a_, b_, a_]; return norm(d + [0, .15, 0])
    h.form = (form, .74)
    for L_ in (0, 1, 2, 3, 4):   # von unten nach oben, damit die oberen Lagen decken
        p0, zug = ((-38, 52), (2, 60), (40, 62), (78, 62), (118, 56))[L_]
        for i in range(n):
            a = (i + .5 * (L_ % 2) + rg.uniform(-.22, .22)) * TAU / n; t = V3(np.cos(a), 0, -np.sin(a)); s = .50 * np.sin(a * 3 + L_ * 1.7) + rg.uniform(-.30, .30); g_ = l * rg.uniform(.85, 1.20)
            for j in (0, 1, -1):
                q = (1, .84, .84)[abs(j)]; o = .46 * j; h_ = (.004, .0015, .0015)[abs(j)]; K = []; rr = (.0135, .0100, .0100)[abs(j)] * (.80 + .20 * l) * rg.uniform(.9, 1.1)
                for u, r_, he in ((0, .55, -.004), (.30, 1.0, .002), (.62, .74, .007), (.86, .36, .012), (1.0, .02, .0175)):
                    ph = np.radians(p0 - zug * u * q * g_ * .95); w_ = a + (o * .16 + (s * .55 + o * .55) * u * .22 * g_); e = aus(w_); hb = h_ + he * (.7 + .3 * l); K.append((*(e * (rm + np.cos(ph) * (a_ + hb)) + V3(0, yk + y0 + np.sin(ph) * (b_ + hb), 0)), max(rr * r_, .0004)))
                h.zart = j != 0 and L_ in (1, 3); m_ = (.10, .45, .20, .55, .05, .30)[(i * 2 + L_ + j) % 6]; h.locke(kn, K, L0 * (1 - m_) + L1 * m_, flach=.42, seite=tuple(t), n=9 if j == 0 else 7, m=5 if j == 0 else 4, wurzel=.60, spitze=1.10, streu=.05, rillen=2); h.zart = False
    h.form = None


def schnurkante(g, mitte, weit, a0, a1, zmin, n=61, hub=.0):
    """Kante einer Öffnung (Kapuze, Kopftuch) von vorn finden: je Winkel der kleinste Abstand, bei dem der Blick den Stoff vorn trifft statt die Innenwand hinten."""
    g.fertig(); A = np.linspace(a0, a1, n); R = np.linspace(weit * .25, weit * 1.5, 120); a, r = np.meshgrid(A, R, indexing='ij'); P = np.stack([mitte[0] + np.sin(a) * r, mitte[1] + np.cos(a) * r, np.full_like(r, mitte[2] + .45)], -1).reshape(-1, 3)
    for _ in range(90): P[:, 2] -= np.clip(g.f(P), 0, .05) * .85 + 0
    P = P.reshape(n, len(R), 3); ok = P[..., 2] > zmin; i = np.where(ok.any(1), ok.argmax(1), 0); L = P[np.arange(n), i][ok.any(1)]
    from scipy.ndimage import gaussian_filter1d as gl; L = gl(L, 1.6, axis=0, mode='nearest'); return L + V3(0, 0, hub)


def glattbahn(L, s=1.6, rund=False):
    from scipy.ndimage import gaussian_filter1d as gl; return gl(np.asarray(L, float), s, axis=0, mode='wrap' if rund else 'nearest')

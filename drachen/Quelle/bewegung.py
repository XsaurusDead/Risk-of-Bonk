"""Bewegungswerk der neuen Drachen. Eine Haltung beschreibt Rumpf, Kopfziel, Schwanz, Füße und Flügel; daraus werden die Knochen gerechnet:
Hals als Kurve mit fester Länge zum Kopfziel, Beine mit inverser Kinematik, Schwanz und Zierknochen als gedämpfte Federketten, Fingerstrahlen
biegen sich unter dem Luftwiderstand. Zeiten in Sekunden Clipzeit (das Spiel spielt Angriffe mit Rate 1,2)."""
import numpy as np
from math import sin, cos, pi, sqrt
FPS = 30; UNTER = 4   # Zwischenschritte der Federn je Bild


def _r(ax, d): c, s = cos(d * pi / 180), sin(d * pi / 180); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]] if ax == 0 else [[c, 0, s], [0, 1, 0], [-s, 0, c]] if ax == 1 else [[c, -s, 0], [s, c, 0], [0, 0, 1]], float)
RX = lambda d: _r(0, d); RY = lambda d: _r(1, d); RZ = lambda d: _r(2, d)
def YXZ(x=0, y=0, z=0): return RY(y) @ RX(x) @ RZ(z)
def norm(v): return v / max(1e-9, sqrt(float(v @ v)))
def achsdreh(n, d): n = norm(n); a = d * pi / 180; K = np.array([[0, -n[2], n[1]], [n[2], 0, -n[0]], [-n[1], n[0], 0]]); return np.eye(3) + sin(a) * K + (1 - cos(a)) * K @ K
def von_nach(a, b):
    """Kleinste Drehung, die Richtung a nach b bringt."""
    v = np.array([a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]); c = float(a @ b)
    if c < -.9999: q = np.array([1.0, 0, 0]) if abs(a[0]) < .9 else np.array([0, 1.0, 0]); return achsdreh(np.cross(a, q), 180)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)
def quat(M):
    t = M[0, 0] + M[1, 1] + M[2, 2]
    if t > 0: s = sqrt(t + 1) * 2; q = [(M[2, 1] - M[1, 2]) / s, (M[0, 2] - M[2, 0]) / s, (M[1, 0] - M[0, 1]) / s, s / 4]
    else: i = int(np.argmax(np.diag(M))); j, k = (i + 1) % 3, (i + 2) % 3; s = sqrt(max(1e-12, 1 + M[i, i] - M[j, j] - M[k, k])) * 2; q = [0, 0, 0, (M[k, j] - M[j, k]) / s]; q[i] = s / 4; q[j] = (M[j, i] + M[i, j]) / s; q[k] = (M[k, i] + M[i, k]) / s
    q = np.array(q); return q / np.linalg.norm(q)
def slerp_m(A, B, k):
    D = A.T @ B; c = (np.trace(D) - 1) / 2; an = np.degrees(np.arccos(np.clip(c, -1, 1)))
    if an < .01: return A
    ax = np.array([D[2, 1] - D[1, 2], D[0, 2] - D[2, 0], D[1, 0] - D[0, 1]])
    if an > 179.5: ax = np.sqrt(np.maximum(0, (np.diag(D) + 1) / 2))
    return A @ achsdreh(ax, an * k)
weich = lambda x: (lambda c: c * c * (3 - 2 * c))(min(1.0, max(0.0, x)))
def bogen(t, *pts, art=None):
    """Wert zur Zeit t auf Stützpunkten (Zeit, Wert): weich, ohne Überschwingen (monotone Kurve)."""
    if t <= pts[0][0]: return np.asarray(pts[0][1], float) if np.ndim(pts[0][1]) else float(pts[0][1])
    for (a, u), (b, v) in zip(pts, pts[1:]):
        if t <= b: k = weich((t - a) / max(1e-6, b - a)); r = np.asarray(u, float) * (1 - k) + np.asarray(v, float) * k; return r if r.ndim else float(r)
    return np.asarray(pts[-1][1], float) if np.ndim(pts[-1][1]) else float(pts[-1][1])


# ================================================================ Haltung
class Haltung:
    """Alle Regler einer Pose. Winkel in Grad, Wege in Metern."""
    def __init__(self):
        self.h = np.zeros(3); self.hd = np.zeros(3)            # Hüfte: Versatz und Drehung (Neigung, Drehung, Rollen)
        self.r = np.zeros(3)                                    # Rücken bis Brust: Neigung, Drehung, Rollen (auf drei Wirbel verteilt)
        self.k = np.zeros(3); self.kd = np.zeros(3)             # Kopf: Versatz gegen die Ruhelage, Blick (Neigung, Drehung, Rollen)
        self.kf = 1.0                                           # wie stark der Kopf dem Hüftversatz folgt (Vögel halten den Kopf ruhig: 0,3)
        self.hals = np.zeros(2)                                 # Halsansatz: Neigung, Drehung der Anfangsrichtung
        self.maul = 0.0; self.zunge = np.zeros(2); self.lid = 0.0; self.kehle = 0.0; self.brust = 0.0
        self.s = np.zeros(4)                                    # Schwanz: Ansatz (Neigung hoch +, Drehung), Krümmung je Gelenk (hoch +, seitlich)
        self.s2 = np.zeros(2)                                   # Krümmung der hinteren Schwanzhälfte (hoch +, seitlich)
        self.f = {q: np.zeros(5) for q in ('FL', 'FR', 'HL', 'HR')}   # Fuß: Versatz x, y, z, Abrollen, Zehen
        self.am = {q: 0.0 for q in ('FL', 'FR', 'HL', 'HR')}    # 0: Fuß steht im Raum, 1: hängt am Rumpf
        self.w = {'L': np.array([20.0, 0, 0, .55, 1, 0, 0]), 'R': np.array([20.0, 0, 0, .55, 1, 0, 0])}   # Flügel: hoch, zurück, Verwindung, gefaltet 0..1, gespreizt 0..1, Neigung (vorn hoch), Biegung der Finger
        self.hw = np.zeros(4)                                   # zweites Schwingenpaar (Phönix): Zugabe zu hoch, zurück, gefaltet; Stärke der Mitbewegung - 1
        self.hul = 0.0                                          # 0..1: Schwingen legen sich wie eine Schale um den Körper
        self.x = {}                                             # Zusatzknochen: Name -> (Neigung, Drehung, Rollen) oder Maß
        self.rolle = 0.0                                        # ganzer Drache um seine Längsachse gerollt (Grad), Achse durch Brust und Hüfte
        self.dreh = 0.0; self.achse = -.6                       # ganzer Drache um eine senkrechte Achse bei z = achse gedreht (Grad)
        self.eng = .60                                          # wie nah der Kopf an die Brust darf (Anteil der Halslänge)
        self.straff = 1.0                                       # Muskelspannung des Schwanzes: größer = folgt schneller
        self.frei = 0.0                                         # Höhe über Boden, die das Spiel addiert (Schwanz und Flügel dürfen tiefer)
        self.wind = 0.0                                         # Fahrtwind von vorn (m/s): streckt Schwanz und Federn
    def kopie(self): return self.zu(self, 0)
    def fluegel(self, hoch=None, zurueck=None, dreh=None, falt=None, spreiz=None, neig=None, bieg=None, seite='LR'):
        for s in seite:
            for i, v in enumerate((hoch, zurueck, dreh, falt, spreiz, neig, bieg)):
                if v is not None: self.w[s][i] = v
        return self
    def fuss(self, q, o=(0, 0, 0), roll=0.0, zeh=0.0, am=None):
        for k in ([q] if len(q) == 2 else [q[0] + s for s in 'LR']):
            sg = 1 if k[1] == 'L' else -1; self.f[k] = np.array([o[0] * (sg if len(q) == 1 else 1), o[1], o[2], roll, zeh], float)
            if am is not None: self.am[k] = am
        return self
    def zu(self, o, k):
        """Mischung: k = 0 diese Haltung, 1 die andere."""
        n = Haltung(); m = lambda a, b: np.asarray(a, float) * (1 - k) + np.asarray(b, float) * k
        for a in ('h', 'hd', 'r', 'k', 'kd', 'hals', 'zunge', 's', 's2', 'hw'): setattr(n, a, m(getattr(self, a), getattr(o, a)))
        for a in ('kf', 'maul', 'lid', 'kehle', 'brust', 'frei', 'wind', 'hul', 'dreh', 'rolle', 'achse', 'eng', 'straff'): setattr(n, a, float(m(getattr(self, a), getattr(o, a))))
        for q in n.f: n.f[q] = m(self.f[q], o.f[q]); n.am[q] = float(m(self.am[q], o.am[q]))
        for s in 'LR': n.w[s] = m(self.w[s], o.w[s])
        for b in set(self.x) | set(o.x): n.x[b] = m(self.x.get(b, (0, 0, 0)), o.x.get(b, (0, 0, 0)))
        return n
    def plus(self, **a):
        for n, v in a.items(): setattr(self, n, getattr(self, n) + np.asarray(v, float) if np.ndim(v) else getattr(self, n) + v)
        return self


def folge(t, *kf):
    """Haltungen nacheinander: (Zeit, Haltung oder Funktion[, Form]). Form: 'w' weich (Vorgabe), 's' schnell hinein (Schlag), 'a' schnell heraus und lange ausklingend, 'l' gleichmäßig, Zahl = Potenz."""
    H = lambda p: p(t) if callable(p) else p
    if t <= kf[0][0]: return H(kf[0][1]).kopie()
    for a, b in zip(kf, kf[1:]):
        if t <= b[0]:
            u = (t - a[0]) / max(1e-6, b[0] - a[0]); f = b[2] if len(b) > 2 else 'w'; k = weich(u) if f == 'w' else u ** 2.6 if f == 's' else 1 - (1 - u) ** 2.8 if f == 'a' else u if f == 'l' else u ** f; return H(a[1]).zu(H(b[1]), k)
    return H(kf[-1][1]).kopie()


# ================================================================ Knochen aus der Haltung
class Rig:
    def __init__(self, S, lid=None, faltung=None, ketten=(), bodenfrei=0.0):
        self.S = S; self.n = len(S.B); self.P = S.P; self.H = S.H; self.I = S.I; self.lid = lid; self.T0 = np.array([S.H[i] - (S.H[p] if p >= 0 else 0) for i, p in enumerate(S.P)]); self.nt = sum(b[0].startswith('Tail') for b in S.B)
        self.hk = [n for n in S.N if n.startswith('Neck')]; self.hp = np.array([S[n] for n in self.hk] + [S['Head']]); self.hl = np.linalg.norm(np.diff(self.hp, axis=0), axis=1); self.fal = faltung or dict(schulter=45, ellbogen=-85, hand=108, finger=(0, -24, -46, -66)); self.ketten = ketten; self.nf = sum(n.startswith('Finger') and n.endswith('L') and n[6].isdigit() and len(n) == 8 for n in S.N); self.sch = [S[f'Tail{i + 1}'] for i in range(self.nt)] + [S.schwanz[-1]]; self.bf = bodenfrei; self.nachzug = {}
        self.sp = [(S.finger[k][1], S.finger[k][2]) for k in range(self.nf)]

    def rechne(self, h, zustand=None, dt=1 / 30):
        """Haltung -> (Weltdrehung, Weltlage, lokale Drehung, lokale Verschiebung, Maße)."""
        S, I, n = self.S, self.I, self.n; L = [None] * n; T = self.T0.copy(); W = [None] * n; X = np.zeros((n, 3)); M = {}
        def setz(b, R=None, welt=None):
            i = I[b]; p = self.P[i]; X[i] = (X[p] + W[p] @ T[i]) if p >= 0 else T[i]
            if welt is not None: W[i] = welt; L[i] = (W[p].T @ welt) if p >= 0 else welt
            else: L[i] = np.eye(3) if R is None else R; W[i] = (W[p] @ L[i]) if p >= 0 else L[i]
            return i
        T[I['Hips']] = T[I['Hips']] + h.h; setz('Root'); setz('Hips', YXZ(*h.hd)); r = h.r
        for b, a in (('Spine', .25), ('Spine2', .35), ('Chest', .40)): setz(b, YXZ(r[0] * a, r[1] * a, r[2] * a))
        # ---- Kopfziel und Halskurve
        c = I['Chest']; T1 = self.T0[I[self.hk[0]]]; p0 = X[c] + W[c] @ T1; kopf = YXZ(*h.kd); ziel = S['Head'] + h.k + h.h * h.kf; d0r = norm(self.hp[1] - self.hp[0]); d0 = W[c] @ (YXZ(h.hals[0], h.hals[1]) @ d0r); d1 = norm(kopf @ norm(np.array([0, .35, 1.0]))); pts = self.halskurve(p0, d0, ziel, d1, h.eng); xc, xk = W[c][:, 0], kopf[:, 0]; m = len(self.hk)
        for i, b in enumerate(self.hk):
            r0 = norm(self.hp[i + 1] - self.hp[i]); d = norm(pts[i + 1] - pts[i]); k = (i + .5) / m; x = xc * (1 - k) + xk * k; x = norm(x - d * (x @ d)); x0 = np.array([1.0, 0, 0]); F0 = np.stack([r0, x0, np.cross(r0, x0)], 1); F1 = np.stack([d, x, np.cross(d, x)], 1); setz(b, welt=F1 @ F0.T)
        setz('Head', welt=kopf); setz('Jaw', RX(-self.S.kiefer + h.maul)); setz('Throat')
        if 'Tongue1' in I: setz('Tongue1', YXZ(h.zunge[0], h.zunge[1])); setz('Tongue2', YXZ(h.zunge[0] * 1.3, h.zunge[1] * 1.4))
        for s, sg in (('L', 1), ('R', -1)):
            if 'Lid' + s in I: setz('Lid' + s, achsdreh(self.lid * [1, sg, sg] , 62 * max(h.lid, .13)) if self.lid is not None else None)
        if 'Kehle' in I: setz('Kehle'); M['Kehle'] = np.ones(3) * (1 + h.kehle); setz('Brust'); M['Brust'] = np.array([1 + h.brust, 1 + h.brust * .8, 1 + h.brust * .5])
        # ---- Beine
        for q, (a, b, c_, d) in dict(F=('Arm', 'Fore', 'Hand', 'Fingers'), H=('Thigh', 'Shin', 'Foot', 'Toes')).items():
            for s, sg in (('L', 1), ('R', -1)):
                f = h.f[q + s]; am = h.am[q + s]; vor = I['Chest'] if q == 'F' else I['Hips']; zeh = S[d + s]
                if q == 'F' and 'Clav' + s in I: z = np.clip(f[2] * (1 - am), -1.2, 1.2); setz('Clav' + s, YXZ(-z * 9 - f[1] * 5, sg * z * 4, 0)); el = I['Clav' + s]
                else: el = vor
                g0 = zeh + f[:3]; gw = X[vor] + W[vor] @ (g0 - self.H[vor]); ziel = g0 * (1 - am) + gw * am; RF = slerp_m(np.eye(3), W[vor], am) @ RX(f[3]); ia, ib, ic, id_ = (I[x + s] for x in (a, b, c_, d)); H_ = self.H
                kn = ziel + RF @ (H_[ic] - H_[id_]); wa = X[el] + W[el] @ self.T0[ia]; l1, l2 = np.linalg.norm(H_[ib] - H_[ia]), np.linalg.norm(H_[ic] - H_[ib]); v = kn - wa; dd = min(max(np.linalg.norm(v), abs(l1 - l2) + .02), (l1 + l2) * .996); u = norm(v); u0 = norm(H_[ic] - H_[ia]); po = H_[ib] - H_[ia]; po = norm(po - u0 * (po @ u0)); pw = W[vor] @ po; pw = norm(pw - u * (pw @ u)); x = (l1 * l1 - l2 * l2 + dd * dd) / (2 * dd); hh = sqrt(max(0, l1 * l1 - x * x)); K = wa + u * x + pw * hh; A = wa + u * dd
                nr, nn = np.cross(u0, po), np.cross(u, pw); B = lambda q_, m_: np.stack([q_, m_, np.cross(q_, m_)], 1); setz(a + s, welt=B(norm(K - wa), nn) @ B(norm(H_[ib] - H_[ia]), nr).T); setz(b + s, welt=B(norm(A - K), nn) @ B(norm(H_[ic] - H_[ib]), nr).T); setz(c_ + s, welt=RF); setz(d + s, RX(f[4]))
        # ---- Schwanz
        for i in range(self.nt): k = 1.0 if i else 0.0; hi = ss_(i, self.nt); a = h.s[2] * (1 - hi) + h.s2[0] * hi; b = h.s[3] * (1 - hi) + h.s2[1] * hi; setz(f'Tail{i + 1}', YXZ((h.s[0] if i == 0 else 0) + a * k, (h.s[1] if i == 0 else 0) + b * k))
        # ---- Flügel
        for s, sg in (('L', 1), ('R', -1)): self.fluegel(h, s, sg, setz, X, W)
        for b in S.N:
            if W[I[b]] is None: v = h.x.get(b); setz(b, YXZ(*v) if v is not None and np.ndim(v) else None)
        if h.rolle:
            a = I['Hips']; b = I['Chest']; q = norm(X[b] - X[a]); m = (X[a] + X[b]) / 2; R = achsdreh(q, h.rolle); W = [R @ w for w in W]; X = (X - m) @ R.T + m; L[0] = R; T[0] = m - R @ m; W[0] = R
        if h.dreh:
            R = RY(h.dreh); c = np.array([0, 0, h.achse]); W = [R @ w for w in W]; X = (X - c) @ R.T + c; L[0] = R; T[0] = c - R @ c
        return W, X, L, T, M

    def fluegel(self, h, s, sg, setz, X, W, bieg=None):
        ho, zu, dr, fa, sp, ne, bi = h.w[s]; q = self.fal; hu = norm((self.S['WingFore' + s] - self.S['Wing' + s])); c = self.I['Chest']; g = weich(fa); R = RX(ne) @ RZ(sg * ho) @ RY(sg * zu) @ achsdreh(hu, -sg * dr) @ RY(sg * q['schulter'] * g)
        u = weich(h.hul); wf, wh = RY(sg * q['ellbogen'] * g), RY(sg * q['hand'] * g)
        if u > 0:   # Hülle: Fläche hochkant (Federspitzen nach unten), Arm und Hand krümmen sich nach vorn um den Leib
            R = teil(R, RY(sg * -18) @ RZ(sg * -10) @ RX(-101), u); wf = teil(wf, RZ(sg * -70) @ RX(-6), u); wh = teil(wh, RZ(sg * -66) @ RX(-10), u)
        setz('Wing' + s, R); setz('WingFore' + s, wf); setz('WingHand' + s, wh); eng = (1 - (1 - g) * sp) * (1 - u) + .34 * u; bi = bi * (1 - u) - 16 * u
        if 'PlumeA' + s in self.I:   # Phönix: Armschwingen drehen sich beim Falten gegen den Arm, das hintere Paar folgt dem vorderen verzögert
            setz('PlumeA' + s, RY(sg * -34 * g * (1 - u))); setz('PlumeB' + s, RY(sg * 36 * g * (1 - u))); v = self.nachzug.get(s); v = h.w[s] if v is None else v; f2 = weich(min(1, v[3] * 1.12 + h.hw[2])); st = 1 + h.hw[3]
            if 'PlumeW1' + s in self.I:
                W1, W2, W3 = RX(v[5] * .6) @ RZ(sg * (v[0] * .72 * st + h.hw[0] - 14 * f2)) @ RY(sg * (v[1] * .7 + h.hw[1] + 30 * f2)), RZ(sg * v[0] * .08) @ RY(sg * -40 * f2), RZ(sg * v[0] * .14) @ RY(sg * 74 * f2)
                if u > 0: W1, W2, W3 = teil(W1, RY(sg * -4) @ RZ(sg * -20) @ RX(-98), u), teil(W2, RZ(sg * -52), u), teil(W3, RZ(sg * -58), u)
                setz('PlumeW1' + s, W1); setz('PlumeW2' + s, W2); setz('PlumeW3' + s, W3)
        for k in range(self.nf):
            a, b = self.sp[k]; d1 = norm((b - a) * [sg, 1, 1]); ax = np.cross(np.array([0, 1.0, 0]), d1) * -1; e = bieg[k] if bieg is not None else 0; w = RY(sg * q['finger'][k] * eng); setz(f'Finger{k + 1}{s}', w @ achsdreh(ax, (bi * .35 + e * .45))); setz(f'Finger{k + 1}b{s}', achsdreh(ax, bi + e))

    def halskurve(self, p0, d0, p1, d1, eng=.6):
        """Punkte der Halsgelenke auf einer Kurve fester Länge von p0 (Richtung d0) nach p1 (Richtung d1)."""
        ges = self.hl.sum(); v = p1 - p0; ab = np.linalg.norm(v)
        if ab > ges * .985: p1 = p0 + v / ab * ges * .985
        elif ab < ges * eng: q = norm(v + d0 * (ges * eng - ab)); p1 = p0 + q * ges * eng   # sonst knickt der Hals ein
        u = np.linspace(0, 1, 41)[:, None]; h00, h10, h01, h11 = 2 * u ** 3 - 3 * u ** 2 + 1, u ** 3 - 2 * u ** 2 + u, -2 * u ** 3 + 3 * u ** 2, u ** 3 - u ** 2; lo, hi = 0.0, 6.0 * ges
        for _ in range(22):
            m = (lo + hi) / 2; C = h00 * p0 + h10 * d0 * m + h01 * p1 + h11 * d1 * m * .8; l = np.linalg.norm(np.diff(C, axis=0), axis=1).sum()
            if l > ges: hi = m
            else: lo = m
        a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; z = np.r_[0, np.cumsum(self.hl)] / ges * a[-1]; return np.stack([np.interp(z, a, C[:, k]) for k in range(3)], 1)


def teil(A, B, u):
    """Drehung zwischen A und B (0..1) auf kürzestem Weg."""
    D = A.T @ B; w = np.arccos(np.clip((np.trace(D) - 1) / 2, -1, 1))
    if w < 1e-4: return A
    a = np.array([D[2, 1] - D[1, 2], D[0, 2] - D[2, 0], D[1, 0] - D[0, 1]]); return A @ achsdreh(norm(a), np.degrees(w) * u)


def ss_(i, n): x = min(1.0, max(0.0, (i - n * .35) / (n * .3))); return x * x * (3 - 2 * x)


# ================================================================ Clip: Haltungen abtasten, Federn darüberlegen
class Kette:
    """Federkette über Knochen, die hintereinander hängen. hz: Eigenfrequenz am Ansatz und an der Spitze, d: Dämpfung, masse: Wirkung von Beschleunigung, wind: Wirkung des Fahrtwinds."""
    def __init__(self, namen, spitze, hz=(3.2, 1.6), d=.55, masse=.5, wind=.02, boden=None, last=0.0): self.n, self.sp, self.hz, self.d, self.masse, self.wind, self.boden, self.last = namen, np.asarray(spitze, float), hz, d, masse, wind, boden, last


def clip(rig, fn, dauer, schleife=False, fps=FPS):
    """Tastet fn(t) -> Haltung ab. Schleifen laufen dreimal durch, damit die Federn eingeschwungen sind."""
    nb = int(round(dauer * fps)); bilder = nb + 1; sch = 1 / fps; runden = 3 if schleife else 1; vorlauf = 0 if schleife else 12; S, I = rig.S, rig.I; Z = {}; aus = []; bz = {s: np.zeros((rig.nf, 2)) for s in 'LR'}; alt = {}; ges = runden * nb + (1 if not schleife else 0) + vorlauf; letzt = None
    rig.nachzug = {}
    for b in range(ges):
        t = (b % nb) * sch if schleife else max(0, b - vorlauf) * sch; h = fn(t)
        for s in 'LR': n = rig.nachzug.get(s); rig.nachzug[s] = h.w[s].copy() if n is None else n + (h.w[s] - n) * (1 - np.exp(-sch / .15))
        W, X, L, T, M = rig.rechne(h); neu = {}
        # Fingerstrahlen biegen sich gegen die Bewegung der Flügelspitze durch die Luft
        for s, sg in (('L', 1), ('R', -1)):
            hand = I['WingHand' + s]; v = np.zeros(rig.nf)
            for k in range(rig.nf):
                sp = X[hand] + W[hand] @ ((S.finger[k][2] - S.hand) * [sg, 1, 1]) if False else X[I[f'Finger{k + 1}{s}']] + W[I[f'Finger{k + 1}{s}']] @ ((rig.sp[k][1] - rig.sp[k][0]) * [sg, 1, 1]); key = (s, k); v[k] = 0 if key not in alt else float((sp - alt[key]) @ W[hand][:, 1]) / sch; neu[key] = sp
            soll = np.clip(-v * 1.55, -34, 34) * (1 - .8 * weich(h.w[s][3])); z = bz[s]
            for _ in range(UNTER): a = (2 * pi * 3.4) ** 2 * (soll - z[:, 0]) - 2 * .62 * 2 * pi * 3.4 * z[:, 1]; z[:, 1] += a * sch / UNTER; z[:, 0] += z[:, 1] * sch / UNTER
            setz = _setzer(rig, W, X, L, T); rig.fluegel(h, s, sg, setz, X, W, z[:, 0].copy())
        alt = neu
        # Flügelspitzen über dem Boden halten: Schulter anheben
        for s, sg in (('L', 1), ('R', -1)):
            setz = _setzer(rig, W, X, L, T); fl = rig.bf - h.frei + .05; tief = lambda: min(min((X[I[f'Finger{k + 1}b{s}']] + W[I[f'Finger{k + 1}b{s}']] @ ((rig.sp[k][1] - rig.sp[k][0] if False else S.finger[k][2] - S.finger[k][1]) * [sg, 1, 1]))[1] for k in range(rig.nf)), X[I['WingHand' + s]][1])
            if h.frei < 5 and tief() < fl:
                h0 = h.w[s][0]; lo, hi = 0.0, 70.0
                for _ in range(9):
                    m = (lo + hi) / 2; h.w[s][0] = h0 + m; rig.fluegel(h, s, sg, setz, X, W, bz[s][:, 0]); lo, hi = (m, hi) if tief() < fl else (lo, m)
                h.w[s][0] = h0 + hi; rig.fluegel(h, s, sg, setz, X, W, bz[s][:, 0]); h.w[s][0] = h0
        for K in rig.ketten: _feder(rig, K, h, W, X, L, T, Z, sch)
        if (schleife and b >= (runden - 1) * nb) or (not schleife and b >= vorlauf): aus.append((W, X.copy(), L, T, M, h))
    if schleife: aus.append(aus[0])
    return aus


def _setzer(rig, W, X, L, T):
    def setz(b, R=None, welt=None):
        i = rig.I[b]; p = rig.P[i]; X[i] = X[p] + W[p] @ T[i]
        if welt is not None: W[i] = welt; L[i] = W[p].T @ welt
        else: L[i] = np.eye(3) if R is None else R; W[i] = W[p] @ L[i]
        return i
    return setz


def _feder(rig, K, h, W, X, L, T, Z, dt):
    """Jedes Glied strebt zur ungefederten Lage, je weiter hinten, desto träger: So läuft die Bewegung als Welle durch, ohne sich aufzuschaukeln."""
    n = len(K.n); setz = _setzer(rig, W, X, L, T); Rs = [W[rig.I[b]] for b in K.n]
    for j, b in enumerate(K.n):
        i = rig.I[b]; p = rig.P[i]; ruhe = (rig.H[rig.I[K.n[j + 1]]] if j + 1 < n else K.sp) - rig.H[i]; l = np.linalg.norm(ruhe); r0 = ruhe / l; X[i] = X[p] + W[p] @ T[i]; R = Rs[j]; soll = R @ r0; z = Z.get(b)
        if z is None: z = Z[b] = [soll.copy(), np.zeros(3), X[i].copy(), None]
        v = (X[i] - z[2]) / dt; a = np.zeros(3) if z[3] is None else np.clip((v - z[3]) / dt, -60, 60); z[2] = X[i].copy(); z[3] = v; k = j / max(1, n - 1); om = 2 * pi * (K.hz[0] * (1 - k) + K.hz[1] * k) * (h.straff if K.boden else 1); d, w = z[0], z[1]
        for _ in range(UNTER):
            f = om * om * (soll - d) - 2 * K.d * om * w - a * K.masse / max(l, .25) * .35 + np.array([0, -K.last * om * om * .02, -h.wind * K.wind * om * om * .12]); f = f - d * (f @ d); w += f * dt / UNTER; d = norm(d + w * dt / UNTER); w -= d * (w @ d)
        if K.boden is not None and h.frei < 5:
            lo = (K.boden[0] * (1 - k) + K.boden[1] * k) - h.frei; y = X[i][1] + d[1] * l
            if y < lo: s = np.clip((lo - X[i][1]) / l, -.98, .98); q = np.array([d[0], 0, d[2]]); q = norm(q) * sqrt(1 - s * s); d = np.array([q[0], s, q[2]]); w[1] = max(0.0, w[1])
        z[0], z[1] = d, w; setz(b, welt=von_nach(soll, d) @ R)
    letzt = rig.I[K.n[-1]]
    for i in range(rig.n):   # was an der Kette hängt, mitnehmen
        if rig.P[i] == letzt and rig.S.N[i] not in K.n: setz(rig.S.N[i], L[i])


def bahnen(rig, aus, dauer, fps=FPS, tol=.0009):
    """Bilder -> sparsame Bahnen je Knochen (Drehung, Lage, Maß); Stützen, die sich aus den Nachbarn ergeben, fallen weg."""
    ts = np.linspace(0, dauer, len(aus)); D, P, M = {}, {}, {}
    for i, n in enumerate(rig.S.N):
        q = np.array([quat(a[2][i]) for a in aus])
        for k in range(1, len(q)):
            if q[k] @ q[k - 1] < 0: q[k] = -q[k]
        D[n] = sparen(ts, q, tol); p = np.array([a[3][i] for a in aus])
        if np.ptp(p, 0).max() > 1e-4 or np.abs(p[0] - rig.T0[i]).max() > 1e-4: P[n] = sparen(ts, p, .0015)
    for n in aus[0][4]:
        m = np.array([a[4][n] for a in aus])
        if np.abs(m - 1).max() > 1e-3: M[n] = sparen(ts, m, .002)
    return D, P, M


def sparen(ts, v, tol):
    if np.ptp(v, 0).max() < tol: return ts[[0, -1]], v[[0, 0]]
    beh = np.zeros(len(ts), bool); beh[[0, -1]] = True; st = [(0, len(ts) - 1)]
    while st:
        a, b = st.pop()
        if b - a < 2: continue
        k = ((ts[a:b + 1] - ts[a]) / (ts[b] - ts[a]))[:, None]; e = np.abs(v[a:b + 1] - (v[a] * (1 - k) + v[b] * k)).max(1); j = int(e.argmax())
        if e[j] > tol: beh[a + j] = True; st += [(a, a + j), (a + j, b)]
    return ts[beh], v[beh]

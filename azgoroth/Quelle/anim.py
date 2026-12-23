"""Bewegungen von Azgoroth. Rumpf, Hals, Schwanz und Flügel vorwärts, Beine per inverser Kinematik (Füße bleiben am Boden).
Zeiten in Sekunden Clipzeit; das Spiel spielt Angriffe mit Rate 1,2 ab, Treffer liegen also bei Ausholzeit x 1,2."""
import json, os
import numpy as np
from skelett import *

FPS = 30
PAR = [IDX[p] if p else -1 for _, _, p in BONES]; HD = np.array([h for _, h, _ in BONES])
RX = lambda d: _r(0, d); RY = lambda d: _r(1, d); RZ = lambda d: _r(2, d)


def _r(ax, d):
    c, s = np.cos(np.radians(d)), np.sin(np.radians(d)); i, j = [(1, 2), (2, 0), (0, 1)][ax]; M = np.eye(3); M[i, i] = M[j, j] = c; M[i, j] = -s; M[j, i] = s; return M


def aa(n, d):
    n = n / np.linalg.norm(n); a = np.radians(d); K = np.array([[0, -n[2], n[1]], [n[2], 0, -n[0]], [-n[1], n[0], 0]]); return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K


def quat(M):
    t = np.trace(M)
    if t > 0: s = np.sqrt(t + 1) * 2; q = [(M[2, 1] - M[1, 2]) / s, (M[0, 2] - M[2, 0]) / s, (M[1, 0] - M[0, 1]) / s, s / 4]
    else:
        i = int(np.argmax(np.diag(M))); j, k = (i + 1) % 3, (i + 2) % 3; s = np.sqrt(max(1e-12, 1 + M[i, i] - M[j, j] - M[k, k])) * 2; q = [0, 0, 0, (M[k, j] - M[j, k]) / s]; q[i] = s / 4; q[j] = (M[j, i] + M[i, j]) / s; q[k] = (M[k, i] + M[i, k]) / s
    q = np.array(q); return q / np.linalg.norm(q)


unit = lambda v: v / max(1e-9, np.linalg.norm(v))
smooth = lambda x: (lambda c: c * c * (3 - 2 * c))(np.clip(x, 0, 1))


def key(t, *pts):
    """Weiche Interpolation durch (Zeit, Wert)-Stützpunkte."""
    if t <= pts[0][0]: return np.asarray(pts[0][1], float)
    for (a, u), (b, v) in zip(pts, pts[1:]):
        if t <= b: k = smooth((t - a) / max(1e-6, b - a)); return np.asarray(u, float) * (1 - k) + np.asarray(v, float) * k
    return np.asarray(pts[-1][1], float)


# Flügelebene je Seite: Normale und Winkel der Finger zum vierten Finger (zum Zusammenfalten)
TAIL_R = [0.47, 0.39, 0.32, 0.26, 0.205, 0.16, 0.12, 0.085, 0.05]
WING = {}
for sx, s in ((1, 'L'), (-1, 'R')):
    w = head('WingHand' + s); tips = [np.array(p) * [sx, 1, 1] - w for p in FINGER_TIPS]; n = unit(np.cross(unit(tips[0]), unit(tips[3])))
    ang = [np.degrees(np.arctan2(n @ np.cross(unit(v), unit(tips[3])), unit(v) @ unit(tips[3]))) for v in tips]; WING[s] = (n, ang)


class Pose:
    def __init__(self):
        self.r = {}; self.t = {}; self.s = {}; self.floor = True; self.aim = None; self.air = 0.0   # air: Sprunghöhe, die das Spiel addiert (als negative Bodenhöhe)
        self.feet = {k: dict(o=np.zeros(3), pitch=0.0, toe=0.0) for k in ('FL', 'FR', 'HL', 'HR')}
        self.fold = {'L': 0.5, 'R': 0.5}; self.flap = {'L': 0.0, 'R': 0.0}; self.sweep = {'L': 8.0, 'R': 8.0}; self.twist = {'L': 0.0, 'R': 0.0}

    def rot(self, b, x=0, y=0, z=0):
        self.r[b] = self.r.get(b, np.eye(3)) @ RY(y) @ RX(x) @ RZ(z); return self

    def neck(self, x, y=0, z=0):
        """x, y, z: Werte für Neck1..Neck4 (Folge oder Zahl)."""
        f = lambda v, i: float(v[i]) if np.ndim(v) else float(v)
        for i in range(4): self.rot(f'Neck{i + 1}', f(x, i), f(y, i), f(z, i))
        return self

    def wings(self, flap=0, fold=0.5, sweep=8, twist=0):
        for s in 'LR': self.flap[s] = flap; self.fold[s] = fold; self.sweep[s] = sweep; self.twist[s] = twist
        return self

    def foot(self, k, o=(0, 0, 0), pitch=0.0, toe=0.0): self.feet[k] = dict(o=np.asarray(o, float), pitch=pitch, toe=toe); return self

    def mix(self, o, k):
        """Zwischen zwei Haltungen überblenden (k = 0: diese, 1: die andere)."""
        k = float(k); n = Pose(); I = np.eye(3); l = lambda a, b: np.asarray(a, float) * (1 - k) + np.asarray(b, float) * k
        for b in set(self.r) | set(o.r):
            A, B = self.r.get(b, I), o.r.get(b, I); D = A.T @ B; an = np.degrees(np.arccos(np.clip((np.trace(D) - 1) / 2, -1, 1)))
            n.r[b] = A if an < 0.01 else A @ aa(np.array([D[2, 1] - D[1, 2], D[0, 2] - D[2, 0], D[1, 0] - D[0, 1]]), an * k)
        for b in set(self.t) | set(o.t): n.t[b] = l(self.t.get(b, (0, 0, 0)), o.t.get(b, (0, 0, 0)))
        for b in set(self.s) | set(o.s): n.s[b] = tuple(l(self.s.get(b, (1, 1, 1)), o.s.get(b, (1, 1, 1))))
        for f in self.feet: n.feet[f] = {q: l(self.feet[f][q], o.feet[f][q]) if q == 'o' else float(l(self.feet[f][q], o.feet[f][q])) for q in ('o', 'pitch', 'toe')}
        for w in ('fold', 'flap', 'sweep', 'twist'): setattr(n, w, {s: float(l(getattr(self, w)[s], getattr(o, w)[s])) for s in 'LR'})
        a, b = self.aim, o.aim
        if a is not None or b is not None: a = a or (*b[:3], 0.0); b = b or (*a[:3], 0.0); n.aim = tuple(l(a, b))
        n.air = float(l(self.air, o.air)); return n

    def plumes(self, t, w, amp=6, lift=0):
        for a, ph in (('L', 0.0), ('M', 1.1), ('R', 2.2)):
            for j in range(4): self.rot(f'Plume{a}{j + 1}', lift + 0.6 * amp * np.sin(w * t - 0.9 * j + ph), amp * np.sin(w * t * 1.0 - 0.8 * j + ph + 1.3) * (0.7 + 0.2 * j))
        return self

    def tail(self, t, amp=5, w=1.3, lag=0.55, lift=0):
        for i in range(8): self.rot(f'Tail{i + 1}', (lift if i < 2 else 0) + 0.25 * amp * np.sin(w * t * 0.5 - lag * i), amp * np.sin(w * t - lag * i) * (0.5 + 0.09 * i))
        return self

    def solve(self):
        nb = len(BONES); L = [np.eye(3)] * nb; T = [HD[i] - (HD[PAR[i]] if PAR[i] >= 0 else 0) for i in range(nb)]
        for s, sg in (('L', 1), ('R', -1)):
            n, ang = WING[s]; f = self.fold[s]
            self.r['Wing' + s] = RY(sg * self.sweep[s]) @ RZ(sg * self.flap[s]) @ RX(self.twist[s]) @ aa(n, np.sign(ang[0]) * 34 * f)
            self.r['WingFore' + s] = aa(n, -np.sign(ang[0]) * 78 * f); self.r['WingHand' + s] = aa(n, np.sign(ang[0]) * 62 * f)
            for k in range(4): self.r[f'Finger{k + 1}{s}'] = aa(n, 0.8 * f * ang[k])
        for b, R in self.r.items(): L[IDX[b]] = R
        for b, o in self.t.items(): T[IDX[b]] = T[IDX[b]] + np.asarray(o, float)
        WR = [None] * nb; WP = [None] * nb
        for i in range(nb):
            p = PAR[i]
            if p < 0: WR[i], WP[i] = L[i], T[i]; continue
            WR[i] = WR[p] @ L[i]; WP[i] = WP[p] + WR[p] @ T[i]
            nm = BONES[i][0]
            if nm == 'Head' and self.aim is not None:   # Blickrichtung in Weltlage: (Neigung, Drehung, Rollen, Gewicht)
                a, b, c, w = self.aim; D = WR[i].T @ (RY(b) @ RX(a) @ RZ(c)); an = np.degrees(np.arccos(np.clip((np.trace(D) - 1) / 2, -1, 1)))
                if an > 0.01 and w > 0: ax = np.array([D[2, 1] - D[1, 2], D[0, 2] - D[2, 0], D[1, 0] - D[0, 1]]); WR[i] = WR[i] @ aa(ax, an * w); L[i] = WR[p].T @ WR[i]
            if self.floor and nm[:4] in ('Tail', 'Plum'):   # Schwanz und Schweif legen sich auf den Boden statt hindurch
                k = int(nm[-1]); pl = nm[0] == 'P'; off = (PLUME[nm[5]][k] if pl else HD[i + 1] if k < 8 else TAIL_TIP) - HD[i]; v = WR[i] @ off; ln = np.linalg.norm(v); lo = (0.12 if pl else TAIL_R[k] + 0.03) + self.air
                if WP[i][1] + v[1] < lo:
                    y = np.clip(lo - WP[i][1], -0.98 * ln, 0.98 * ln); hz = np.array([v[0], 0, v[2]]); hz = unit(hz) * np.sqrt(ln * ln - y * y); w = np.array([hz[0], y, hz[2]])
                    ax = np.cross(v, w); sn = np.linalg.norm(ax)
                    if sn > 1e-9: WR[i] = aa(ax, np.degrees(np.arctan2(sn, v @ w))) @ WR[i]; L[i] = WR[p].T @ WR[i]
            if self.floor and nm[:-1] == 'Wing':   # Flügel anheben, bis alle Fingerspitzen über dem Boden sind
                s = nm[-1]; sg = 1 if s == 'L' else -1; lf = self.r[f'WingFore{s}']; lh = self.r[f'WingHand{s}']; f0 = IDX['WingFore' + s]; h0 = IDX['WingHand' + s]
                PH = REACH[0] > 1.1; pts = [(np.array(q) * [sg, 1, 1] * REACH[0] - HD[h0], self.r[f'Finger{k + 1}{s}']) for k, q in enumerate(FINGER_TIPS)]
                if PH: V_, G_ = FEDERN[s]; ks = [IDX['Wing' + s], f0, h0] + [IDX[f'Finger{k + 1}{s}'] for k in range(4)]

                def low(d):
                    R = WR[p] @ RY(sg * self.sweep[s]) @ RZ(sg * (self.flap[s] + d)) @ RX(self.twist[s]) @ aa(WING[s][0], np.sign(WING[s][1][0]) * 34 * self.fold[s])
                    e = WP[i] + R @ (HD[f0] - HD[i]); Rf = R @ lf; w = e + Rf @ (HD[h0] - HD[f0]); Rh = Rf @ lh; frei = 0.06 + self.air
                    if PH:   # Federkanten des Phönix mit ihren echten Gewichten
                        Rs = [R, Rf, Rh] + [Rh @ self.r[f'Finger{k + 1}{s}'] for k in range(4)]; Ps = [WP[i], e, w] + [w + Rh @ (HD[ks[3 + k]] - HD[h0]) for k in range(4)]
                        return float(min(w[1], sum(G_[:, q] * (Ps[q][1] + (V_ - HD[ks[q]]) @ Rs[q][1]) for q in range(7)).min())) - frei, R
                    return min([w[1]] + [(w + Rh @ Fk @ q)[1] for q, Fk in pts]) - frei, R
                m, R = low(0.0)
                if m < 0:
                    a_, b_ = 0.0, 80.0
                    for _ in range(14):
                        c_ = (a_ + b_) / 2; m, R = low(c_); a_, b_ = (c_, b_) if m < 0 else (a_, c_)
                    WR[i] = low(b_)[1]; L[i] = WR[p].T @ WR[i]
            leg = {'Arm': ('F', ('Arm', 'Fore', 'Hand', 'Fingers')), 'Thigh': ('H', ('Thigh', 'Shin', 'Foot', 'Toes'))}.get(nm[:-1])
            if leg is None: continue
            s = nm[-1]; a, b, c, d = (IDX[x + s] for x in leg[1]); ft = self.feet[leg[0] + s]
            goal = WP[0] + WR[0] @ (HD[d] + ft['o']); RF = WR[0] @ RX(ft['pitch']); ank = goal + RF @ (HD[c] - HD[d])
            l1 = np.linalg.norm(HD[b] - HD[a]); l2 = np.linalg.norm(HD[c] - HD[b]); v = ank - WP[a]; dd = np.clip(np.linalg.norm(v), abs(l1 - l2) + 0.02, (l1 + l2) * 0.998); u = unit(v)
            u0 = unit(HD[c] - HD[a]); pole0 = HD[b] - HD[a]; pole0 = unit(pole0 - u0 * (pole0 @ u0)); pole = WR[p] @ pole0; pole = unit(pole - u * (pole @ u))
            x = (l1 * l1 - l2 * l2 + dd * dd) / (2 * dd); h = np.sqrt(max(0, l1 * l1 - x * x)); kn = WP[a] + u * x + pole * h; an = WP[a] + u * dd
            nr, nn = np.cross(u0, pole0), np.cross(u, pole); B = lambda q, m: np.stack([q, m, np.cross(q, m)], 1)
            R1 = B(unit(kn - WP[a]), nn) @ B(unit(HD[b] - HD[a]), nr).T; R2 = B(unit(an - kn), nn) @ B(unit(HD[c] - HD[b]), nr).T
            L[a] = WR[p].T @ R1; WR[a] = R1; L[b] = R1.T @ R2; L[c] = R2.T @ RF; L[d] = RF.T @ RX(ft['toe'])
        return L, T, WR, WP


CLIPS = []
REACH = [1.03]   # Reichweite der Fingerspitzen über dem Boden: Flughaut 1,03, Federn 1,34
_F = np.array(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'federkanten.json')))['punkte']) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'federkanten.json')) else np.zeros((1, 10))
FEDERN = {'L': (_F[:, :3], _F[:, 3:]), 'R': (_F[:, :3] * [-1, 1, 1], _F[:, 3:])}   # äußerste Punkte der Federflügel (federkanten.py)


def clip(name, dur, loop=False, form='LP'):
    """form: L = Lavaform, P = Phönix."""
    def deco(fn): CLIPS.append((name, dur, loop, fn, form)); return fn
    return deco


W2 = 2 * np.pi


def base(t, T, breath=1.0):
    """Ruhehaltung mit Atmung; Ausgangslage aller Clips. Alle Schwingungen sind ganze Zyklen über T."""
    p = Pose(); b = np.sin(W2 * t / T)
    p.t['Hips'] = np.array([0, -0.06 + 0.02 * b * breath, 0]); p.rot('Chest', -1.2 * b * breath); p.neck([4 + b, 2, -2 - b, -3]); p.rot('Head', 4 + 1.2 * b); p.rot('Jaw', 3 + 1.5 * b)
    p.wings(-4 + 2.5 * b, 0.55 + 0.02 * b, 14); return p


@clip('Idle', 6.0, True)
def idle(t):
    T = 6.0; p = base(t * 2, T); a = W2 * t / T
    look = 14 * np.sin(a) + 5 * np.sin(2 * a + 1); p.neck(0, [look * 0.2, look * 0.25, look * 0.3, look * 0.25]); p.rot('Head', 2 * np.sin(2 * a), look * 0.35, 3 * np.sin(a + 0.6)); p.tail(t, 7, W2 / T, 0.6)
    r = key(t, (0, 0), (3.6, 0), (4.0, 1), (4.35, 0.6), (4.8, 0), (6, 0)); p.rot('Jaw', 13 * r); s = 1 + 0.12 * r; p.s['Throat'] = (s, s, s)   # leises Grollen
    k = key(t, (0, 0), (1.2, 0), (1.5, 1), (1.9, 0), (6, 0)); p.fold['L'] -= 0.12 * k; p.fold['R'] -= 0.12 * k; p.flap['L'] += 7 * k; p.flap['R'] += 7 * k
    p.rot('Chest', 0, 0, 1.0 * np.sin(a)); return p


def gait(p, t, T, S, duty, lift, ph, bend=1.0):
    for k, f0 in ph.items():
        u = (t / T + f0) % 1.0
        if u < duty: v = u / duty; z = S / 2 - S * v; y = 0.0; pit = 26 * smooth((v - 0.65) / 0.35); toe = 0
        else: v = (u - duty) / (1 - duty); z = -S / 2 + S * smooth(v); y = lift * np.sin(np.pi * v) ** 0.8; pit = 26 + 30 * np.sin(np.pi * v) - 26 * smooth(v); toe = 25 * np.sin(np.pi * v)
        p.foot(k, (0, y + 0.0025 * pit, z + (0.12 if k[0] == 'H' else 0.05)), pit * bend, toe)
    return p


@clip('Walk', 1.15, True)
def walk(t):
    T = 1.15; a = W2 * t / T; p = base(0, 1); p.t['Hips'] = np.array([0.05 * np.sin(a), -0.13 + 0.035 * np.cos(2 * a), 0]); p.rot('Hips', 1.5 * np.sin(2 * a), 4 * np.sin(a), -3 * np.cos(a)); p.rot('Spine', 0, -3 * np.sin(a)); p.rot('Chest', -1.5 * np.sin(2 * a), -5 * np.sin(a + 0.4), 5 * np.cos(a + 0.4))
    gait(p, t, T, 1.4, 0.58, 0.32, {'HL': 0, 'FL': 0.75, 'HR': 0.5, 'FR': 0.25}); p.neck([6, 5, 2, -2 + 2 * np.sin(2 * a)], [2 * np.sin(a), 1.5 * np.sin(a), 0, 0]); p.rot('Head', -3 - 2.5 * np.sin(2 * a), 1.5 * np.sin(a)); p.tail(t, 8, W2 / T, 0.7)
    p.wings(-5 + 3 * np.sin(2 * a), 0.68, 18); return p


@clip('Move', 0.9, True)
def move(t):
    T = 0.9; a = W2 * t / T; p = base(0, 1); p.t['Hips'] = np.array([0, -0.2 + 0.075 * np.cos(2 * a - 0.5), 0]); p.rot('Hips', 3 * np.sin(2 * a), 3 * np.sin(a), 0); p.rot('Spine', -2 * np.sin(2 * a), -2 * np.sin(a)); p.rot('Chest', 2 + 2 * np.sin(2 * a + 1), -4 * np.sin(a), 3 * np.cos(a))
    gait(p, t, T, 1.65, 0.5, 0.46, {'HL': 0, 'FR': 0.02, 'HR': 0.5, 'FL': 0.52}); p.neck([14, 11, 6, 2 + 2 * np.sin(2 * a)]); p.rot('Head', -20 - 3 * np.sin(2 * a)); p.rot('Jaw', 8 + 3 * np.sin(a)); p.tail(t, 8, W2 / T, 0.6, lift=4)
    p.wings(4 + 9 * np.sin(2 * a), 0.5, 22); return p


@clip('Attack', 1.7, form='L')
def attack(t):   # 0 Hieb: Prankenschlag mit Biss, Treffer bei 0,78 s
    p = base(0, 1); q = key(t, (0, 0), (0.5, 1), (0.6, 1), (0.8, -1), (1.02, -0.8), (1.6, 0)); w = max(q, 0); h = max(-q, 0)
    p.t['Hips'] = np.array([0.12 * h - 0.05 * w, -0.06 + 0.03 * w - 0.14 * h, -0.42 * w + 0.6 * h]); p.rot('Hips', -9 * w + 5 * h, -5 * w + 7 * h); p.rot('Spine', -7 * w + 3 * h, -7 * w + 9 * h); p.rot('Chest', -8 * w + 5 * h, -9 * w + 13 * h, 9 * w - 9 * h)
    pw = key(t, (0, (0, 0, 0)), (0.28, (-0.25, 0.8, 0.0)), (0.55, (-0.75, 2.0, 0.3)), (0.7, (0.1, 1.6, 1.55)), (0.8, (1.0, 0.75, 1.75)), (0.98, (1.25, 0.12, 1.1)), (1.1, (1.1, 0.0, 0.8)), (1.35, (0.5, 0.3, 0.4)), (1.6, (0, 0, 0)))
    p.foot('FR', pw, key(t, (0, 0), (0.5, 60), (0.7, -35), (0.82, -10), (1.0, 0), (1.3, 30), (1.6, 0)), key(t, (0, 0), (0.5, 70), (0.68, -45), (0.82, 25), (1.0, 0), (1.7, 0)))
    p.neck([-13 * w + 17 * h, -12 * w + 13 * h, -6 * w + 6 * h, 6 * w - 2 * h], [-4 * w + 4 * h] * 4); p.rot('Head', 14 * w - 24 * h, 0, 8 * h); p.rot('Jaw', key(t, (0, 0), (0.45, 16), (0.68, 38), (0.8, 30), (0.88, 2), (1.2, 8), (1.7, 0)))
    p.aim = (6 * w + 24 * h, -6 * w + 20 * h, 10 * h, key(t, (0, 0), (0.4, 1), (1.05, 1), (1.6, 0)))
    p.wings(-4 + 26 * w - 12 * h, 0.55 - 0.25 * w - 0.2 * h, 14 - 10 * w + 6 * h); p.tail(t * 3, 5, 2.0, 0.6); p.rot('Tail2', 0, 10 * w - 14 * h); p.rot('Tail4', 0, 8 * w - 12 * h); return p


@clip('Leap', 2.7, form='L')
def leap(t):   # 1 Sprung: Absprung bei 0,9 s, Flug (Höhe kommt vom Spiel), Einschlag bei 1,8 s
    p = base(0, 1); p.air = -4 * np.sin(np.pi * np.clip((t - 0.9) / 0.9, 0, 1)); air = key(t, (0.86, 0), (1.05, 1), (1.6, 1), (1.8, 0))
    p.t['Hips'] = np.array([0, key(t, (0, -0.06), (0.62, -0.72), (0.76, -0.74), (0.93, 0.18), (1.2, 0.1), (1.72, 0.05), (1.86, -0.72), (2.05, -0.6), (2.6, -0.06)), key(t, (0, 0), (0.7, -0.4), (0.95, 0.35), (1.3, 0.1), (1.8, 0.0), (2.6, 0))])
    p.rot('Hips', key(t, (0, 0), (0.68, 7), (0.95, -24), (1.3, -12), (1.68, 6), (1.84, 9), (2.1, 4), (2.6, 0))); p.rot('Chest', key(t, (0, 0), (0.7, 8), (0.95, -12), (1.4, 0), (1.84, 8), (2.6, 0)))
    for k, sg in (('FL', 1), ('FR', -1)):
        p.foot(k, key(t, (0, (0, 0, 0)), (0.84, (0, 0, 0)), (1.0, (0, 1.0, 0.45)), (1.35, (0, 1.1, 0.5)), (1.66, (sg * 0.2, 0.7, 0.95)), (1.8, (sg * 0.25, 0, 0.55)), (2.2, (sg * 0.2, 0, 0.45)), (2.36, (sg * 0.1, 0.18, 0.2)), (2.55, (0, 0, 0))), key(t, (0.8, 0), (1.0, 65), (1.4, 50), (1.7, -20), (1.82, 0)), key(t, (0.8, 0), (1.0, 60), (1.4, 40), (1.7, -30), (1.84, 0)))
    for k in ('HL', 'HR'): p.foot(k, key(t, (0, (0, 0, 0)), (0.9, (0, 0, 0)), (1.02, (0, 0.3, -0.75)), (1.3, (0, 0.75, -0.2)), (1.65, (0, 0.5, 0.35)), (1.84, (0, 0, 0.2)), (2.3, (0, 0, 0.1)), (2.6, (0, 0, 0))), key(t, (0.6, 0), (0.88, 40), (1.05, 75), (1.4, 45), (1.8, 0)), key(t, (0.88, 0), (1.05, 60), (1.5, 20), (1.8, 0)))
    fl = key(t, (0, -4), (0.62, 44), (0.8, 48), (1.04, -46), (1.34, 40), (1.56, 30), (1.86, -40), (2.1, -26), (2.65, -4)); p.wings(fl, key(t, (0, 0.55), (0.6, 0.12), (1.04, 0.0), (1.2, 0.22), (1.4, 0.0), (1.9, 0.05), (2.65, 0.55)), key(t, (0, 14), (0.7, -8), (1.04, 8), (1.4, -4), (1.86, 4), (2.65, 14)), key(t, (0.8, 0), (0.92, 14), (1.1, 0), (1.3, -10), (1.6, 0)))
    p.neck([key(t, (0, 0), (0.7, 16), (1.0, -6), (1.5, 10), (1.86, 24), (2.6, 0)), key(t, (0, 0), (0.7, 8), (1.0, 2), (1.5, 6), (1.86, 12), (2.6, 0)), 0, 0]); p.rot('Head', key(t, (0, 0), (0.7, -22), (1.0, 6), (1.5, 4), (1.86, -30), (2.2, -22), (2.6, 0))); p.rot('Jaw', key(t, (0, 0), (0.7, 6), (1.0, 14), (1.72, 12), (1.86, 38), (2.2, 24), (2.6, 0)))
    p.aim = (key(t, (0, 4), (0.7, 2), (1.0, -12), (1.4, 14), (1.72, 20), (1.88, -4), (2.6, 4)), 0, 0, key(t, (0, 0), (0.4, 1), (2.1, 1), (2.6, 0)))
    p.tail(t * 2, 4 + 5 * air, 1.8, 0.6, lift=key(t, (0, 0), (0.7, 5), (0.95, 9), (1.4, 5), (1.84, 7), (2.6, 0))); return p


@clip('Volley', 2.4, form='L')
def volley(t):   # 2 Glutbälle: Stöße bei 0,96 s und 1,62 s (zweite Salve ab Phase 2)
    p = base(0, 1); a = key(t, (0, 0), (0.78, 1), (0.86, 1), (0.98, -1), (1.12, -0.7), (1.42, 0.65), (1.5, 0.65), (1.63, -1), (1.8, -0.7), (2.35, 0)); w, h = max(a, 0), max(-a, 0); g = key(t, (0, 0), (0.8, 1), (0.94, 1.15), (1.08, 0.25), (1.45, 1), (1.6, 1.1), (1.76, 0.2), (2.3, 0))
    p.t['Hips'] = np.array([0, -0.06 + 0.02 * w - 0.12 * h, -0.28 * w + 0.22 * h]); p.rot('Hips', -8 * w + 3 * h); p.rot('Chest', -11 * w + 6 * h); p.neck([-15 * w + 15 * h, -14 * w + 14 * h, -8 * w + 8 * h, 5 * w + 2 * h]); p.rot('Head', 24 * w - 24 * h); p.rot('Jaw', 10 * w + 40 * h); p.aim = (12 * w - 9 * h + 4, 0, 0, key(t, (0, 0), (0.4, 1), (1.85, 1), (2.35, 0)))
    s = 1 + 0.3 * g; p.s['Throat'] = (s, s, s * 1.1); p.wings(-4 + 20 * w - 8 * h, 0.55 - 0.3 * w - 0.12 * h, 14 - 8 * w); p.tail(t * 2, 5, 1.8, 0.6); return p


@clip('Roar', 2.2, form='L')
def roar(t):   # 3 Ruf, Eruption, Meteore: steht bei 0,55 s aufgebäumt, brüllt bis 1,2 s (Wirkung bei 1,08 bis 1,56 s), stampft bei 1,45 s auf
    t = float(np.interp(t, [0, 0.55, 1.2, 1.45, 2.2], [0, 0.95, 2.0, 2.32, 3.2]))
    p = base(0, 1); r = key(t, (0, 0), (0.25, -0.22), (0.95, 1), (2.0, 1), (2.3, -0.28), (2.55, -0.18), (3.15, 0)); u, d = max(r, 0), max(-r, 0); j = key(t, (0, 0), (0.75, 0.15), (1.0, 1), (2.05, 1), (2.35, 0.5), (2.9, 0)); sh = j * np.sin(t * 46) * 0.8
    p.t['Hips'] = np.array([0, -0.06 - 0.12 * u - 0.55 * d, -0.3 * u + 0.15 * d]); p.rot('Hips', -31 * u + 8 * d); p.rot('Spine', -9 * u); p.rot('Chest', -10 * u + 6 * d + sh * 0.5)
    for k, sg in (('FL', 1), ('FR', -1)): p.foot(k, key(t, (0, (0, 0, 0)), (0.3, (0, 0, 0)), (0.62, (sg * 0.2, 1.0, 0.1)), (0.98, (sg * 0.5, 2.15, 0.35)), (2.0, (sg * 0.45, 2.05, 0.45)), (2.3, (sg * 0.15, 0, 0.35)), (2.75, (sg * 0.12, 0, 0.3)), (2.9, (sg * 0.05, 0.14, 0.12)), (3.08, (0, 0, 0))), key(t, (0.3, 0), (0.7, 60), (1.0, 38), (2.0, 34), (2.24, -12), (2.32, 0)), key(t, (0.3, 0), (0.7, 75), (1.0, -10), (2.0, -14), (2.3, 0)) + 6 * j * np.sin(t * 9 + sg))
    p.neck([8 * u + 14 * d + sh, 3 * u + 8 * d, -4 * u, -6 * u]); p.rot('Head', key(t, (0, 0), (0.9, 6), (1.05, 4), (1.6, 16), (2.05, 18), (2.32, -26), (3.1, 0)) + sh, 7 * j * np.sin(t * 3.2)); p.rot('Jaw', 44 * j + sh); s = 1 + 0.35 * j; p.s['Throat'] = (s, s, s)
    p.aim = (key(t, (0, 4), (0.95, -30), (1.5, -14), (2.05, -10), (2.34, -2), (3.1, 4)) + sh, 8 * j * np.sin(t * 3.2), 0, key(t, (0, 0), (0.5, 1), (2.6, 1), (3.1, 0)))
    p.wings(-4 + 36 * u - 26 * d + 5 * j * np.sin(t * 7), key(t, (0, 0.55), (0.9, 0.0), (2.4, 0.0), (3.1, 0.55)), key(t, (0, 14), (0.95, -12), (2.0, -12), (2.4, 4), (3.1, 14)), -6 * u); p.tail(t * 2, 5, 1.8, 0.6, lift=13 * u + 2 * d); return p


@clip('Breath', 4.3)
def breath(t):   # Feueratem: atmet bis 1,26 s ein, speit bis 3,6 s
    p = base(0, 1); w = key(t, (0, 0), (1.0, 1), (1.14, 1), (1.3, 0)); f = key(t, (1.12, 0), (1.34, 1), (3.6, 1), (4.1, 0)); sh = f * np.sin(t * 38)
    p.t['Hips'] = np.array([0, -0.06 + 0.04 * w - 0.2 * f, -0.4 * w + 0.12 * f]); p.rot('Hips', -10 * w + 4 * f); p.rot('Spine', -5 * w); p.rot('Chest', -12 * w + 7 * f + 0.4 * sh)
    p.neck([-17 * w + 20 * f, -15 * w + 19 * f, -8 * w + 12 * f, 6 * w + 2 * f + 0.4 * sh], [0, 1.5 * f * np.sin(t * 2.6), 2 * f * np.sin(t * 2.6), 0]); p.rot('Head', 26 * w - 44 * f + 0.6 * sh, 1.5 * f * np.sin(t * 2.6)); p.rot('Jaw', 8 * w + 43 * f + 0.8 * sh); p.aim = (14 * w - 10 * f + 0.7 * sh, 4 * f * np.sin(t * 2.6), 0, key(t, (0, 0), (0.5, 1), (3.65, 1), (4.2, 0))); g = 1 + 0.25 * w + 0.4 * f + 0.05 * sh; p.s['Throat'] = (g, g, g * 1.1)
    p.wings(-4 + 22 * w + 14 * f + 2 * f * np.sin(t * 9), 0.55 - 0.35 * w - 0.33 * f, 14 - 12 * w - 4 * f)
    for k, sg in (('FL', 1), ('FR', -1)): st = key(t, (1.05, 0), (1.3, 1), (3.65, 1), (4.05, 0)); p.foot(k, (sg * 0.18 * st, 0.16 * np.sin(np.pi * smooth((t - 1.05) / 0.25)) + 0.16 * np.sin(np.pi * smooth((t - 3.65) / 0.4)), 0.3 * st))
    p.tail(t * 2, 5, W2 / 4, 0.6); return p


@clip('Hit', 0.6)
def hit(t):
    p = base(0, 1); h = key(t, (0, 0), (0.12, 1), (0.25, 0.8), (0.6, 0)); p.t['Hips'] = np.array([0.04 * h, -0.06 - 0.12 * h, -0.2 * h]); p.rot('Chest', -5 * h, 5 * h, 4 * h); p.neck([-9 * h, -10 * h, -6 * h, 5 * h], [5 * h] * 4); p.rot('Head', 13 * h, 9 * h, 11 * h); p.rot('Jaw', 24 * h); p.wings(-4 + 15 * h, 0.55 - 0.13 * h, 14); p.tail(t * 6, 6 * h, 2, 0.6); return p


@clip('Death', 2.8, form='L')
def death(t):   # bäumt sich auf, bricht vorn ein, sinkt zu Boden; ab 1,5 s löst das Spiel den Körper auf
    p = base(0, 1); u = key(t, (0, 0), (0.42, 1), (0.6, 1), (1.05, 0)); c = key(t, (0.6, 0), (1.25, 1)); c2 = key(t, (0.85, 0), (1.6, 1)); st = np.exp(-max(0, t - 1.6) * 3) * np.sin(max(0, t - 1.6) * 14) * 0.03
    p.t['Hips'] = np.array([0.2 * c2, -0.06 - 0.05 * u - 1.02 * c2 + st, -0.15 * u + 0.25 * c]); p.rot('Hips', -14 * u + 6 * c * (1 - c2) + 2 * c2, 4 * c2, -9 * c2); p.rot('Chest', -9 * u + 7 * c - 4 * c2, 0, -4 * c2)
    p.neck([-6 * u + 30 * c + 5 * c2, -8 * u + 18 * c + 6 * c2, -8 * u + 4 * c - 2 * c2, -6 * c2], [6 * c, 7 * c, 8 * c, 6 * c]); p.rot('Head', 18 * u); p.rot('Jaw', 40 * u + 12 * c * (1 - c2) + 9 * c2); p.aim = (22 * c * (1 - c2) + 5 * c2, 26 * c, 14 * c2, c); s = 1 + 0.3 * u - 0.55 * c2; p.s['Throat'] = (s, s, s)
    for k, sg in (('FL', 1), ('FR', -1)): p.foot(k, (sg * 0.55 * c2, 0.55 * u * (1 - c) * (0.4 if sg > 0 else 1), 0.5 * c2 + 0.1 * u), 45 * u * (1 - c), 30 * u * (1 - c))
    for k, sg in (('HL', 1), ('HR', -1)): p.foot(k, (sg * 0.5 * c2, 0, 0.35 * c2))
    p.wings(-4 + 34 * u - 44 * c2, 0.55 - 0.45 * u - 0.3 * c2, 14 - 8 * u + 14 * c2); p.flap['R'] += 5 * c2; p.tail(t * 2, 6 * (1 - c2), 2, 0.6, lift=4 * u + 1 * c2)
    for i in range(3, 9): p.rot(f'Tail{i}', -1.2 * c2)
    return p


# ================================================================ Weitere Angriffe am Boden
def folge(t, *kf):
    """Haltungen nacheinander: (Zeit, Haltung[, Schärfe]). Schärfe > 1 lässt den Übergang spät und schlagartig kommen."""
    if t <= kf[0][0]: return kf[0][1]
    for a, b in zip(kf, kf[1:]):
        if t <= b[0]: k = (t - a[0]) / max(1e-6, b[0] - a[0]); e = b[2] if len(b) > 2 else 1; return a[1].mix(b[1], smooth(k ** e))
    return kf[-1][1]


def stand(): return base(0, 1)


def ausholen(sg=-1, k=1.0):   # Pranke hoch (sg = -1 rechts, 1 links)
    p = stand(); p.t['Hips'] = np.array([0, -0.02, -0.4 * k]); p.rot('Hips', -9 * k, 5 * sg * k); p.rot('Spine', -7 * k, 7 * sg * k); p.rot('Chest', -8 * k, 9 * sg * k, -9 * sg * k); p.foot('FR' if sg < 0 else 'FL', (0.75 * sg * k, 2.0 * k, 0.3), 60 * k, 70 * k)
    p.neck([-13 * k, -12 * k, -6 * k, 6 * k], [4 * sg * k] * 4); p.rot('Jaw', 14); p.aim = (8, 6 * sg, 0, 1); p.wings(20 * k, 0.32, 5); p.rot('Tail2', 0, -10 * sg * k); p.rot('Tail4', 0, -8 * sg * k); return p


def schlagen(sg=-1, tief=0.75):   # Pranke quer durchgezogen
    p = stand(); p.t['Hips'] = np.array([-0.12 * sg, -0.2, 0.6]); p.rot('Hips', 5, -7 * sg); p.rot('Spine', 3, -9 * sg); p.rot('Chest', 5, -13 * sg, 9 * sg); p.foot('FR' if sg < 0 else 'FL', (-1.0 * sg, tief, 1.75), -12, 22)
    p.neck([12, 9, 4, 0], [-4 * sg] * 4); p.rot('Jaw', 20); p.aim = (14, -16 * sg, -8 * sg, 1); p.wings(-16, 0.36, 20); p.rot('Tail2', 0, 14 * sg); p.rot('Tail4', 0, 12 * sg); return p


def beissen(auf=1.0, vor=1.0, tief=1.0):
    p = stand(); p.t['Hips'] = np.array([0, -0.06 - 0.2 * vor, -0.35 + 1.15 * vor]); p.rot('Hips', 4 * vor); p.rot('Chest', 8 * vor - 6 * (1 - vor)); p.neck([-20 + 45 * vor, -18 + 38 * vor, -9 + 20 * vor, 7 - 4 * vor]); p.rot('Jaw', 46 * auf); p.aim = (16 * tief * vor - 4, 0, 0, 1); p.wings(8 - 10 * vor, 0.45, 12 + 10 * vor)
    for f in ('FL', 'FR'): p.foot(f, (0, 0, 0.35 * vor))
    return p


@clip('Bite', 1.35, form='L')
def bite(t):   # Biss: schneller Ausfall, Treffer bei 0,54 s
    return folge(t, (0, stand()), (0.34, beissen(0.35, 0.0)), (0.54, beissen(1.0, 1.0), 1.8), (0.62, beissen(0.02, 1.0)), (0.82, beissen(0.05, 0.8)), (1.35, stand()))


@clip('Combo', 3.3)
def combo(t):   # Krallenfolge: rechts 0,84 s, links 1,62 s, Biss von oben 2,40 s (Ausholen 0,7 s, dann alle 0,65 s)
    t = float(np.interp(t, [0, 0.84, 1.62, 2.4, 3.3], [0, 0.66, 1.26, 1.92, 2.7]))
    hoch = stand(); hoch.rot('Hips', -16); hoch.rot('Chest', -12); hoch.neck([-18, -16, -8, 8]); hoch.rot('Jaw', 30); hoch.aim = (14, 0, 0, 1); hoch.wings(34, 0.15, -4)
    for f, sg in (('FL', 1), ('FR', -1)): hoch.foot(f, (sg * 0.2, 0.7, 0.3), 40, 30)
    return folge(t, (0, stand()), (0.44, ausholen(-1)), (0.66, schlagen(-1), 1.6), (0.78, schlagen(-1, 0.3)), (1.04, ausholen(1)), (1.26, schlagen(1), 1.6), (1.36, schlagen(1, 0.3)), (1.68, hoch), (1.92, beissen(1.0, 1.05, 2.0), 1.9), (2.0, beissen(0.0, 1.05, 2.0)), (2.2, beissen(0.05, 0.9, 1.6)), (2.7, stand()))


@clip('TailSwipe', 2.1)
def tailswipe(t):   # 7 Schwanzfeger: volle Drehung, der Schwanz trifft von 0,85 bis 1,35 s
    p = stand(); w = key(t, (0, 0), (0.6, 1), (0.8, 0)); s = key(t, (0.62, 0), (1.42, 1)); dr = s * 360 * -1 + 28 * w; h = np.sin(np.pi * np.clip((t - 0.62) / 0.8, 0, 1)); p.r['Root'] = RY(dr)
    p.t['Hips'] = np.array([0, -0.1 - 0.3 * w + 0.1 * h, 0]); p.rot('Chest', 5 * h, -14 * h + 10 * w, 6 * h); p.neck([8 * h, 6 * h, 2 * h, 0], [-9 * h + 6 * w] * 4); p.rot('Jaw', 22 * h); p.wings(-2 + 22 * h, 0.55 - 0.4 * h, 14 - 6 * h)
    for i, (f, ph) in enumerate((('FL', 0), ('HR', 0.15), ('FR', 0.3), ('HL', 0.45))): p.foot(f, (0, 0.32 * max(0, np.sin(2 * np.pi * (1.5 * s + ph))) * (h > 0.02), 0), 25 * h)
    for i in range(1, 9): p.rot(f'Tail{i}', 1.5 * h if i < 3 else 0, 15 * h * (0.6 + 0.08 * i) - 9 * w)
    p.plumes(t, 6, 5 + 6 * h); return p


@clip('WingGust', 2.6, form='L')
def winggust(t):   # 8 Flügelsturm: zwei Schläge nach vorn bei 0,96 s und 1,62 s
    a = stand(); a.t['Hips'] = np.array([0, -0.05, -0.35]); a.rot('Hips', -24); a.rot('Chest', -14); a.neck([2, 0, -4, 2]); a.aim = (4, 0, 0, 1); a.rot('Jaw', 12); a.wings(46, 0.04, 16, -12); a.rot('Tail1', 12); a.rot('Tail2', 8)
    b = stand(); b.t['Hips'] = np.array([0, -0.16, 0.05]); b.rot('Hips', -14); b.rot('Chest', 2); b.neck([16, 12, 6, 0]); b.aim = (2, 0, 0, 1); b.rot('Jaw', 40); b.wings(-6, 0.0, -46, 22); b.rot('Tail1', 8)
    for p, y in ((a, 1.35), (b, 0.95)):
        for f, sg in (('FL', 1), ('FR', -1)): p.foot(f, (sg * 0.3, y, 0.25), 45, 40)
    return folge(t, (0, stand()), (0.7, a), (0.96, b, 1.5), (1.1, b), (1.4, a), (1.62, b, 1.5), (1.82, b), (2.6, stand()))


def aufbaeumen(k=1.0):
    p = stand(); p.t['Hips'] = np.array([0, -0.18 * k, -0.3 * k]); p.rot('Hips', -30 * k); p.rot('Spine', -8 * k); p.rot('Chest', -9 * k); p.neck([6 * k, 2 * k, -4 * k, -4 * k]); p.aim = (6, 0, 0, 1); p.rot('Jaw', 26 * k); p.wings(34 * k, 0.05, -10); p.rot('Tail1', 13 * k); p.rot('Tail2', 9 * k)
    for f, sg in (('FL', 1), ('FR', -1)): p.foot(f, (sg * 0.32, 2.2 * k, 0.5), 30, -10)
    return p


def niederschlag(k=1.0):
    p = stand(); p.t['Hips'] = np.array([0, -0.5 * k, 0.25 * k]); p.rot('Hips', 9 * k); p.rot('Chest', 9 * k); p.neck([20 * k, 12 * k, 2 * k, -4 * k]); p.aim = (8, 0, 0, 1); p.rot('Jaw', 40 * k); p.wings(-30 * k, 0.1, 8)
    for f, sg in (('FL', 1), ('FR', -1)): p.foot(f, (sg * 0.25, 0, 0.65))
    return p


@clip('Stomp', 1.9, form='L')
def stomp(t):   # 9 Lavaspur/Erdriss: bäumt sich auf und stampft beide Pranken bei 0,84 s in den Boden
    return folge(t, (0, stand()), (0.52, aufbaeumen()), (0.62, aufbaeumen()), (0.84, niederschlag(), 1.9), (1.15, niederschlag(0.92)), (1.9, stand()))


@clip('ChargeWind', 1.2)
def chargewind(t):   # Anlauf: senkt die Hörner, scharrt zweimal mit der Pranke
    p = stand(); k = key(t, (0, 0), (0.35, 1)); p.t['Hips'] = np.array([0, -0.22 * k, -0.35 * k]); p.rot('Hips', 5 * k); p.rot('Chest', 6 * k); p.neck([26 * k, 18 * k, 6 * k, -2 * k]); p.aim = (34 * k + 4, 0, 5 * np.sin(t * 9) * k, 1); p.rot('Jaw', 8 * k); p.wings(6 * k, 0.55, 26 * k)
    u = np.clip((t - 0.2) / 0.5, 0, 1) if t < 0.7 else np.clip((t - 0.7) / 0.5, 0, 1); p.foot('FR', (0, 0.45 * np.sin(np.pi * u) ** 1.0, 0.45 * np.cos(2 * np.pi * u) - 0.45 + 0.35 * np.sin(np.pi * u)), 45 * np.sin(np.pi * u)); p.tail(t * 3, 7, 2, 0.6); return p


@clip('Charge', 0.64, True)
def charge(t):   # 10 Sturmangriff: gestreckter Galopp mit gesenkten Hörnern (Schleife, passt zu etwa 7 m/s)
    T = 0.64; a = W2 * t / T; p = stand(); p.t['Hips'] = np.array([0, -0.22 + 0.13 * np.sin(a + 0.4), 0]); p.rot('Hips', 5 * np.sin(a + 1.2)); p.rot('Spine', -9 * np.sin(a + 0.4)); p.rot('Chest', 5 - 6 * np.sin(a + 0.9)); gait(p, t, T, 2.1, 0.42, 0.55, {'HL': 0.0, 'HR': 0.12, 'FL': 0.5, 'FR': 0.62})
    p.neck([24, 18, 8, 0]); p.aim = (30 + 4 * np.sin(a), 0, 0, 1); p.rot('Jaw', 14); p.wings(8 + 6 * np.sin(a), 0.62, 34); p.tail(t, 4, W2 / T, 0.5, lift=6); return p


@clip('BreathSweep', 3.6, form='L')
def breathsweep(t):   # 11 Feuerwalze: Atem schwenkt flach von rechts nach links, 1,08 s bis 2,7 s
    p = breath(t if t < 1.2 else min(3.2, 1.2 + (t - 1.2) * 1.0) if t < 2.75 else 3.2 + (t - 2.75) * 0.94); g = key(t, (0, 0), (0.95, -1), (1.1, -1), (2.7, 1), (2.85, 1), (3.55, 0)); k = key(t, (0.6, 0), (1.1, 1), (2.8, 1), (3.5, 0))
    p.rot('Hips', 0, 7 * g); p.rot('Chest', 2 * k, 10 * g, -3 * g)
    for i, w in enumerate((8, 8, 7, 6)): p.rot(f'Neck{i + 1}', 1.5 * k, w * g)
    a = p.aim or (0, 0, 0, 0); p.aim = (4 * k + a[0] * 0.4, 48 * g, -6 * g, max(a[3], k)); return p


# ================================================================ Wiedergeburt
def kokon(z=0.0):
    """Eingerollt auf dem Boden, Kopf an der Flanke, Schwanz herumgelegt, Flügel als Hülle. Ende von Rebirth = Anfang von Rise."""
    p = Pose(); p.t['Hips'] = np.array([0, -1.0 + 0.03 * z, 0.1]); p.rot('Hips', 2, -6, 3); p.rot('Spine', 3, 8); p.rot('Chest', 6, 13, 4 * z)
    p.neck([36, 26, 14, 4], [24, 30, 34, 30]); p.aim = (26, 158, 12, 1); p.rot('Jaw', 3)
    for i in range(1, 9): p.rot(f'Tail{i}', 0, -26 if i > 1 else -14)
    p.plumes(0, 1, 3)
    for f, sg in (('FL', 1), ('FR', -1)): p.foot(f, (sg * 0.12, 0, 0.35), 0)
    for f, sg in (('HL', 1), ('HR', -1)): p.foot(f, (sg * 0.3, 0, 0.5), 0)
    p.wings(-22 + 3 * z, 0.62, -6, 10); s = 1 + 0.2 * z; p.s['Throat'] = (s, s, s); return p


@clip('Rebirth', 4.2, form='L')
def rebirth(t):   # Tod der ersten Form: letztes Aufbäumen, Zusammenbruch, rollt sich ein (hält ab 3,4 s)
    a = aufbaeumen(0.75); a.aim = (-26, 14, 0, 1); a.rot('Jaw', 18); b = death(1.35); c = death(1.9); z = np.sin(t * 22) * key(t, (0, 0), (0.3, 1), (0.9, 0.6), (1.4, 0), (3.2, 0), (3.6, 0.6), (4.2, 1.2))
    return folge(t, (0, stand()), (0.5, a), (0.75, a), (1.35, b), (1.8, c), (2.1, c), (3.3, kokon(0)), (4.2, kokon(z)))


def schlag(ph, amp=1.0):
    """Ein Flügelschlag: ph 0..0,5 Abschlag, 0,5..1 Aufschlag mit angezogener Hand. -> flap, fold, sweep, twist, Hub"""
    a = W2 * ph; return 5 + 41 * amp * np.cos(a), 0.03 + 0.3 * max(0, -np.sin(a)) ** 1.3 * amp, 2 - 9 * np.sin(a + 0.6) * amp, 12 * np.sin(a) * amp, -0.24 * amp * np.cos(a + 1.0)


def luft(t, T=1.25, amp=1.0, neig=-14.0):
    """Schweben auf der Stelle. Die Flughöhe kommt vom Spiel, der Clip hebt nur mit dem Flügelschlag."""
    p = Pose(); p.air = -30.0; fl, fo, sw, tw, hub = schlag(t / T, amp); p.wings(fl, fo, sw, tw); a = W2 * t / T; p.t['Hips'] = np.array([0, hub, 0]); p.rot('Hips', neig + 2.5 * np.sin(a)); p.rot('Spine', -3 + 1.5 * np.cos(a)); p.rot('Chest', -4 - 2 * np.sin(a + 0.5))
    p.neck([14 + 2 * np.cos(a + 1), 10 + 2 * np.cos(a + 0.6), 3, -2]); p.aim = (10, 0, 0, 1); p.rot('Jaw', 6)
    for k, sg in (('FL', 1), ('FR', -1)): p.foot(k, (sg * 0.06, 0.55 + hub + 0.05 * np.sin(a + sg), 0.12), 48, 38)
    for k, sg in (('HL', 1), ('HR', -1)): p.foot(k, (sg * 0.02, 0.28 + hub + 0.06 * np.sin(a - 0.6 * sg), -0.35), 62, 46)
    for i in range(1, 9): p.rot(f'Tail{i}', (9 if i < 3 else -1.0 * i * 0.6) + 3.0 * np.sin(a - 0.7 * i))
    p.plumes(t, W2 / T, 9, -2); return p


@clip('Fly', 2.5, True, 'P')
def fly(t):
    p = luft(t); a = W2 * t / 2.5; p.aim = (10 + 2 * np.sin(a), 11 * np.sin(a), 0, 1); p.neck(0, 2.2 * np.sin(a))
    for i in range(1, 9): p.rot(f'Tail{i}', 0, 4 * np.sin(a - 0.5 * i))
    return p


def gleiten(t, T=1.5, amp=0.42):
    p = Pose(); p.air = -30.0; fl, fo, sw, tw, hub = schlag(t / T, amp); a = W2 * t / T; p.wings(fl + 6, fo * 0.6, sw + 8, tw + 4); p.t['Hips'] = np.array([0, 0.15 + hub * 0.6, 0]); p.rot('Hips', 5 + 1.5 * np.sin(a)); p.rot('Chest', 3); p.neck([26, 20, 9, 2]); p.aim = (3, 0, 0, 1); p.rot('Jaw', 7)
    for k, sg in (('FL', 1), ('FR', -1)): p.foot(k, (sg * 0.02, 1.0, -0.75), 82, 60)
    for k, sg in (('HL', 1), ('HR', -1)): p.foot(k, (sg * -0.05, 0.95, -1.35), 100, 55)
    for i in range(1, 9): p.rot(f'Tail{i}', (6 if i < 3 else -0.8) + 2 * np.sin(a - 0.6 * i), 2.5 * np.sin(a - 0.5 * i))
    p.plumes(t, W2 / T, 8, 0); return p


@clip('Glide', 1.5, True, 'P')
def glide(t): return gleiten(t)


@clip('Rise', 3.4, form='P')
def rise(t):   # Auferstehung aus der platzenden Hülle: Flügel sprengen auf (0,3 s), Schrei (0,7 bis 1,5 s), Absprung 1,9 s, schwebt
    sprung = stand(); sprung.t['Hips'] = np.array([0, -0.35, 0.05]); sprung.rot('Hips', -8); sprung.rot('Chest', -14); sprung.neck([-10, -12, -10, -6]); sprung.aim = (-38, 0, 0, 1); sprung.rot('Jaw', 40); sprung.wings(52, 0.0, -14, -6); sprung.plumes(t, 5, 8, 4)
    for i in range(1, 9): sprung.rot(f'Tail{i}', 3)
    schrei = aufbaeumen(1.0); schrei.aim = (-24, 9 * np.sin(t * 4), 0, 1); schrei.rot('Jaw', 20 + 1.5 * np.sin(t * 40)); schrei.wings(38 + 5 * np.sin(t * 9), 0.0, -12); schrei.plumes(t, 5, 9, 5); duck = stand(); duck.t['Hips'] = np.array([0, -0.6, -0.1]); duck.rot('Hips', -4); duck.neck([8, 6, 0, -2]); duck.aim = (4, 0, 0, 1); duck.wings(44, 0.05, -4); duck.plumes(t, 5, 7); s = 1.35; schrei.s['Throat'] = (s, s, s)
    z = np.sin(t * 40) * 1.6 * (t < 0.15)
    return folge(t, (0, kokon(0)), (0.08, kokon(z)), (0.34, sprung, 0.7), (0.5, sprung), (0.75, schrei), (1.45, schrei), (1.8, duck), (2.12, luft(t - 1.8), 0.9), (3.4, luft(t - 1.8)))


@clip('TakeOff', 2.6, form='P')
def takeoff(t):   # 14 Abheben: duckt sich, erster Schlag bläst bei 1,02 s alles weg, steigt mit schnellen Schlägen (0,9 s Aufstieg durch das Spiel)
    d = stand(); d.t['Hips'] = np.array([0, -0.65, -0.2]); d.rot('Hips', 5); d.rot('Chest', 6); d.neck([12, 6, 0, 0]); d.aim = (-4, 0, 0, 1); d.wings(50, 0.04, -6); b = luft(0, 1.25, 0.0, -26.0); b.wings(-34, 0.0, 4, 12); b.rot('Jaw', 26); b.aim = (-14, 0, 0, 1)
    return folge(t, (0, stand()), (0.62, d), (0.88, d), (1.06, b, 1.3), (1.32, steigen(t)), (2.0, steigen(t)), (2.6, luft(t)))


@clip('Land', 1.7, form='P')
def land(t):   # aus der Luft auf den Boden: Füße berühren bei 0,95 s (bis dahin Höhe auf 0 senken)
    b = luft(t * 1.2, 0.95, 1.1, -30.0); b.aim = (16, 0, 0, 1); n = niederschlag(0.75); n.rot('Jaw', -18)
    for k in ('HL', 'HR'): b.foot(k, (0, 0.1, 0.25), 15, 10)
    return folge(t, (0, luft(t * 1.0)), (0.55, b), (0.95, n, 1.3), (1.12, n), (1.7, stand()))


# ================================================================ Angriffe in der Luft
def ueber(p, k, fn):
    q = p.mix(p, 0); fn(q); return p.mix(q, k)


@clip('FlyVolley', 3.0, form='P')
def flyvolley(t):   # 2 Feuerspucke aus der Luft: Stöße bei 0,66 s, 1,20 s und 1,74 s (zweite und dritte Salve je nach Stufe)
    p = luft(t, 1.25, 0.8); a = key(t, (0, 0), (0.48, 1), (0.68, -1), (0.8, -0.5), (1.02, 0.8), (1.22, -1), (1.34, -0.5), (1.56, 0.8), (1.76, -1), (1.96, -0.6), (2.6, 0)); w, h = max(a, 0), max(-a, 0)
    p.neck([-16 * w + 14 * h, -14 * w + 14 * h, -8 * w + 8 * h, 4 * w]); p.rot('Chest', -8 * w + 9 * h); p.rot('Jaw', 8 * w + 38 * h); p.aim = (4 * w + 26 * h + 8, 0, 0, 1); p.t['Hips'] = p.t['Hips'] + np.array([0, 0, -0.35 * w + 0.35 * h]); s = 1 + 0.3 * w + 0.1 * h; p.s['Throat'] = (s, s, s); return p


@clip('FlyBreath', 5.6, form='P')
def flybreath(t):   # 4 Flammenbahn: Anflug bis 0,96 s, atmet auf der Stelle ein bis 2,46 s, fegt speiend über die Bahn bis 4,5 s
    k = key(t, (0, 1), (0.7, 1), (1.1, 0), (2.36, 0), (2.62, 1), (4.5, 1), (5.2, 0)); p = luft(t, 1.1, 0.85).mix(gleiten(t, 1.1, 0.3), k); w = key(t, (1.1, 0), (2.2, 1), (2.36, 1), (2.48, 0)); f = key(t, (2.36, 0), (2.5, 1), (4.5, 1), (5.0, 0)); sh = f * np.sin(t * 38)
    p.neck([-18 * w + 14 * f, -16 * w + 16 * f, -8 * w + 16 * f, 5 * w + 14 * f]); p.rot('Chest', -10 * w + 4 * f); p.rot('Jaw', 8 * w + 42 * f + 0.8 * sh); p.aim = (8 * (1 - f) + 8 * w + 60 * f + 0.7 * sh, 7 * f * np.sin(t * 5), 0, 1); s = 1 + 0.35 * w + 0.4 * f + 0.05 * sh; p.s['Throat'] = (s, s, s); return p


def vorhang(auf):   # Flügel weit zurück (auf) oder nach vorn geschlagen
    p = luft(0, 1.25, 0.0, -34.0 if auf else 2.0); p.wings(50 if auf else 4, 0.0, 22 if auf else -58, -16 if auf else 26); p.neck([-6, -4, 0, 0] if auf else [10, 10, 6, 0]); p.rot('Jaw', 4 if auf else 34); p.aim = (10 if auf else 14, 0, 0, 1); p.t['Hips'] = np.array([0, 0.25 if auf else -0.05, -0.55 if auf else 0.45]); return p


@clip('FeatherStorm', 2.7, form='P')
def featherstorm(t):   # Federhagel: Schwingen schlagen bei 0,84 s und 1,56 s nach vorn und schleudern Glutfedern
    a, b = vorhang(True), vorhang(False); p = folge(t, (0, luft(t)), (0.62, a), (0.84, b, 1.5), (1.02, b), (1.36, a), (1.56, b, 1.5), (1.8, b), (2.5, luft(t)), (2.7, luft(t))); p.plumes(t, 5, 4); return p


def krallen():
    p = gleiten(0); p.wings(10, 0.12, 20, 6); p.neck([-6, -4, 0, 0]); p.aim = (20, 0, 0, 1); p.rot('Jaw', 34); p.rot('Hips', -4)
    for k, sg in (('FL', 1), ('FR', -1)): p.foot(k, (sg * 0.35, 0.15, 1.0), 10, -30)
    for k, sg in (('HL', 1), ('HR', -1)): p.foot(k, (sg * 0.2, 0.45, 0.35), 30, -10)
    return p


def steigen(t):   # steiler Steigflug mit kräftigen Schlägen
    p = luft(t, 0.62, 1.15, -40.0); p.neck([-8, -8, -6, 0]); p.aim = (-18, 0, 0, 1); return p


def sammeln():
    s = luft(0, 1.25, 0.0, -38.0); s.wings(54, 0.1, -10); s.neck([-10, -8, -2, 6]); s.aim = (34, 0, 0, 1); s.t['Hips'] = np.array([0, 0.4, -0.5]); return s


def stoss():
    f = gleiten(0); f.rot('Hips', 34); f.wings(20, 0.62, 44, 8); f.neck([-14, -10, -4, 0]); f.aim = (30, 0, 0, 1); f.rot('Jaw', 34)
    for k, sg in (('FL', 1), ('FR', -1)): f.foot(k, (sg * 0.35, 0.35, 1.5), -10, -30)
    for k, sg in (('HL', 1), ('HR', -1)): f.foot(k, (sg * 0.15, 0.9, -0.9), 90, 40)
    return f


@clip('Dive', 3.6, form='P')
def dive(t):   # 1 Sturzflug: sammelt sich bis 1,3 s, stürzt ab 1,38 s und fegt mit den Krallen über den Boden bis etwa 2,6 s, zieht hoch
    s = sammeln(); s.t['Hips'] = s.t['Hips'] + np.array([0.015 * np.sin(t * 40) * (0.6 < t < 1.3), 0, 0]); h = luft(0, 1.25, 0.0, -26.0); h.wings(-44, 0.0, 6); c = krallen(); c.wings(10 + 5 * np.sin(t * 16), 0.12, 20, 6)
    return folge(t, (0, luft(t)), (0.55, s), (1.28, s), (1.48, stoss()), (1.62, stoss()), (1.82, c), (2.62, c), (2.95, h, 1.2), (3.6, luft(t - 2.9)))


@clip('SkyFall', 3.6, form='P')
def skyfall(t):   # 13 Himmelssturz: steigt bis 1,2 s, dreht ab, stürzt ab 2,1 s senkrecht, Aufprall bei 2,40 s
    s = sammeln(); s.aim = (58, 0, 0, 1); f = stoss(); f.rot('Hips', 26); f.aim = (50, 0, 0, 1); n = niederschlag(1.0); n.wings(48, 0.0, -14)
    return folge(t, (0, luft(t)), (0.25, steigen(t)), (1.15, steigen(t)), (1.6, s), (2.0, s), (2.14, f), (2.36, f), (2.4, n), (2.72, n), (3.6, stand()))


@clip('Salvo', 4.8, form='P')
def salvo(t):   # 2 Salve im Bogenflug: ein Feuerstoß alle 0,41 s, der Kopf zielt, die Flügel schlagen durch
    p = luft(t, 0.95, 0.85, -8.0); u = key(t, (0, 0), (0.2, 1), (4.5, 1), (4.8, 0)); b = max(0, np.sin(W2 * (t - 0.16) / 0.408)) ** 2 * u; p.neck([10 * u + 9 * b, 8 * u + 9 * b, 4 * b, 0]); p.rot('Chest', 3 * u + 3 * b); p.rot('Jaw', 10 * u + 26 * b); p.aim = (18 * u + 8, 0, 0, 1); s = 1.1 + 0.2 * b; p.s['Throat'] = (s, s, s); return p


@clip('Quake', 4.1, form='P')
def quake(t):   # 12 Stampfer: beide Pranken bei 0,90 s, 2,04 s und 3,18 s
    a, n = aufbaeumen(0.95), niederschlag(1.0); a.wings(40, 0.0, -10); kf = [(0, stand())]
    for z in (0.9, 2.04, 3.18): kf += [(z - 0.36, a), (z - 0.24, a), (z, n, 1.9), (z + 0.16, niederschlag(0.94))]
    return folge(t, *kf, (4.1, stand()))


@clip('WingStorm', 3.5, form='P')
def wingstorm(t):   # 9 Schwingensturm: Schläge nach vorn bei 0,84 s, 1,50 s, 2,16 s und 2,82 s
    a = stand(); a.t['Hips'] = np.array([0, -0.05, -0.35]); a.rot('Hips', -24); a.rot('Chest', -14); a.neck([2, 0, -4, 2]); a.aim = (4, 0, 0, 1); a.rot('Jaw', 12); a.wings(48, 0.04, 16, -12); a.rot('Tail1', 12); a.rot('Tail2', 8)
    b = stand(); b.t['Hips'] = np.array([0, -0.16, 0.05]); b.rot('Hips', -14); b.rot('Chest', 2); b.neck([16, 12, 6, 0]); b.aim = (2, 0, 0, 1); b.rot('Jaw', 40); b.wings(0, 0.0, -46, 22); b.rot('Tail1', 8); kf = [(0, stand()), (0.6, a)]
    for p, y in ((a, 1.35), (b, 0.95)):
        for f, sg in (('FL', 1), ('FR', -1)): p.foot(f, (sg * 0.3, y, 0.25), 45, 40)
    for z in (0.84, 1.5, 2.16, 2.82): kf += [(z, b, 1.5), (z + 0.1, b)] + ([(z + 0.44, a)] if z < 2.8 else [])
    return folge(t, *kf, (3.5, stand()))


@clip('Stagger', 4.0)
def stagger(t):   # 15 benommen: prallt zurück, taumelt mit hängendem Kopf und schleifenden Flügeln (3,3 s), schüttelt sich
    r = key(t, (0, 0), (0.1, 1), (0.45, 0)); k = key(t, (0.15, 0), (0.6, 1), (3.0, 1), (3.5, 0)); sch = key(t, (3.0, 0), (3.2, 1), (3.6, 0)); a, b = np.sin(t * 2.6), np.sin(t * 4.1 + 1)
    p = stand(); p.t['Hips'] = np.array([0.16 * a * k, -0.38 * k - 0.1 * r, -0.5 * r - 0.1 * k]); p.rot('Hips', -8 * r + 2 * k, 3 * a * k, 5 * a * k); p.rot('Spine', 0, 0, 3 * b * k); p.rot('Chest', 6 * k - 10 * r, 5 * a * k, -6 * a * k)
    p.neck([24 * k - 16 * r, 18 * k - 12 * r, 8 * k, -4 * k], [6 * b * k + 14 * sch * np.sin(t * 34)] * 4, [3 * a * k] * 4); p.aim = (30 * k - 24 * r, 22 * b * k + 26 * sch * np.sin(t * 34), 18 * a * k, 1); p.rot('Jaw', 20 * k + 24 * r); p.wings(-24 * k + 20 * r, 0.42, 16); p.fold['L'] += 0.1 * a * k; p.fold['R'] -= 0.1 * a * k; p.tail(t * 2, 6 * k, 1.6, 0.6)
    for f, sg in (('FL', 1), ('FR', -1)): p.foot(f, (sg * 0.45 * k, 0.16 * max(0, sg * a) * k, 0.3 * k + 0.1 * b * k))
    for f, sg in (('HL', 1), ('HR', -1)): p.foot(f, (sg * 0.25 * k, 0, 0.1 * k))
    return p


@clip('Sow', 5.6, form='P')
def sow(t):   # 7 Glutsaat: schneller Kreisflug, schleudert im Takt Glut nach unten
    p = gleiten(t, 1.0, 0.75); u = key(t, (0, 0), (0.3, 1), (5.2, 1), (5.6, 0)); b = max(0, np.sin(W2 * t / 0.46)) ** 3 * u; g = np.sin(W2 * t / 0.92) * u; p.neck([10 * b, 10 * b, 8 * b, 6 * b], [5 * g] * 4); p.rot('Jaw', 12 * u + 28 * b); p.aim = (12 * u + 30 * b, 26 * g, 0, 1); s = 1.1 + 0.25 * b; p.s['Throat'] = (s, s, s); return p


@clip('FireRing', 5.4, form='P')
def firering(t):   # 5 Feuerkranz: Anflug bis 1,08 s, lädt mit erhobenen Schwingen, schlägt bei 1,92 / 2,64 / 3,36 / 4,08 s
    a = luft(0, 1.25, 0.0, -30.0); a.wings(56, 0.0, -8, -8); a.neck([-6, -6, -2, 2]); a.aim = (2, 0, 0, 1); a.rot('Jaw', 10); a.t['Hips'] = np.array([0, 0.25, -0.1]); b = luft(0, 1.25, 0.0, -16.0); b.wings(-40, 0.0, 2, 12); b.neck([-8, -8, -6, -2]); b.aim = (-20, 0, 0, 1); b.rot('Jaw', 42); b.t['Hips'] = np.array([0, -0.1, 0.05]); s = 1.35; b.s['Throat'] = (s, s, s); kf = [(0, gleiten(t)), (0.6, gleiten(t)), (1.08, luft(t, 1.1)), (1.55, a), (1.74, a)]
    for i in range(4): z = 1.92 + 0.72 * i; kf += [(z, b, 1.4), (z + 0.1, b)] + ([(z + 0.5, a)] if i < 3 else [])
    return folge(t, *kf, (4.9, luft(t, 1.1)), (5.4, luft(t, 1.1)))


@clip('Spin', 2.3, form='P')
def spin(t):   # Feuerrad: zwei schnelle Drehungen mit gestreckten Schwingen, 0,72 s bis 1,8 s
    k = key(t, (0, 0), (0.55, 1), (1.85, 1), (2.25, 0)); s = key(t, (0.6, 0), (1.9, 1)); p = luft(t, 1.25, 1 - 0.95 * k); q = luft(0, 1.25, 0.0, -4.0); q.wings(10, 0.0, 12, 10); q.neck([12, 10, 4, 0]); q.aim = None; q.rot('Jaw', 30); p.aim = None; p = p.mix(q, k); v = np.sin(np.pi * np.clip((t - 0.6) / 1.3, 0, 1))
    p.r['Root'] = RY(-720 * s - 22 * np.sin(np.pi * np.clip(t / 0.6, 0, 1))); p.rot('Hips', 0, 0, 16 * v)
    for i in range(1, 9): p.rot(f'Tail{i}', 0, 9 * v)
    p.plumes(t, 9, 6 + 5 * v); return p


@clip('Nova', 6.0, form='P')
def nova(t):   # 6 Sonnennova: Anflug bis 1,08 s, hüllt sich in die Schwingen und lädt, Explosion bei 4,08 s
    z = np.sin(t * 34) * key(t, (1.8, 0), (2.4, 0.5), (3.9, 1.7), (4.06, 0)); e = luft(0, 1.25, 0.0, -30.0); e.t['Hips'] = np.array([0.02 * z, 0.3 + 0.03 * z, 0]); e.wings(-34 + z, 0.38, -62, 24); e.neck([40, 34, 22, 10]); e.aim = (74, 0, 3 * z, 1); e.rot('Jaw', -4); s = 1.35; e.s['Throat'] = (s, s, s)
    for k, sg in (('FL', 1), ('FR', -1)): e.foot(k, (sg * -0.2, 1.1, 0.35), 70, 60)
    for k, sg in (('HL', 1), ('HR', -1)): e.foot(k, (0, 0.9, 0.35), 50, 50)
    for i in range(1, 9): e.rot(f'Tail{i}', 17 if i < 6 else 10)
    o = luft(0, 1.25, 0.0, -34.0); o.wings(26 + 3 * np.sin(t * 20), 0.0, -6); o.neck([-14, -14, -12, -6]); o.aim = (-52, 0, 0, 1); o.rot('Jaw', 44); o.t['Hips'] = np.array([0, 0.45, 0]); o.s['Throat'] = (s, s, s)
    for k, sg in (('FL', 1), ('FR', -1)): o.foot(k, (sg * 0.75, 0.9, 0.7), 0, -20)
    for k, sg in (('HL', 1), ('HR', -1)): o.foot(k, (sg * 0.5, 0.15, -0.2), 50, 10)
    return folge(t, (0, gleiten(t)), (0.7, gleiten(t)), (1.15, luft(t)), (1.45, vorhang(True)), (2.05, e), (4.02, e), (4.2, o, 0.7), (5.0, o), (5.8, luft(t)), (6.0, luft(t)))


@clip('FlyRoar', 2.6, form='P')
def flyroar(t):   # Schrei in der Luft, Höhepunkt 0,7 s bis 1,8 s
    k = key(t, (0, 0), (0.65, 1), (1.8, 1), (2.45, 0)); p = luft(t, 1.0, 1.1 - 0.25 * k, -14 - 14 * k); p.neck([-8 * k, -9 * k, -8 * k, -4 * k]); p.rot('Jaw', 42 * k + k * np.sin(t * 44)); p.aim = (10 - 36 * k, 12 * k * np.sin(t * 3), 0, 1); s = 1 + 0.35 * k; p.s['Throat'] = (s, s, s); return p


@clip('FlyHit', 0.6, form='P')
def flyhit(t):
    k = key(t, (0, 0), (0.12, 1), (0.25, 0.8), (0.6, 0)); p = luft(t, 1.25, 0.8); p.t['Hips'] = p.t['Hips'] + np.array([0, -0.2 * k, -0.3 * k]); p.rot('Hips', -8 * k, 5 * k, 7 * k); p.neck([-9 * k, -9 * k, -5 * k, 4 * k], [5 * k] * 4); p.aim = (10 - 18 * k, 16 * k, 12 * k, 1); p.rot('Jaw', 26 * k); return p


@clip('DeathFinal', 5.0, form='P')
def deathfinal(t):   # endgültiger Tod: Schrei, Flügel versagen, stürzt (Aufschlag 1,7 s, Höhe bis dahin auf 0), letztes Aufflackern, erlischt
    a = luft(t, 0.8, 0.9, -30.0); a.neck([-14, -14, -10, -6]); a.aim = (-50, 16 * np.sin(t * 5), 0, 1); a.rot('Jaw', 40); f = luft(0, 1.25, 0.0, -20.0); f.rot('Hips', 0, 24, 34); f.wings(62, 0.18, 10); f.neck([-6, 6, 10, 8], [8] * 4); f.aim = (20, 40, 30, 1); f.rot('Jaw', 24); d = death(1.9); e = death(2.75); hb = death(2.4); hb.neck([-14, -12, -8, -4]); hb.aim = (-14, 22, 6, 1); hb.rot('Jaw', 24); d.wings(20, 0.1, 6)
    p = folge(t, (0, luft(t)), (0.4, a), (0.85, a), (1.25, f), (1.62, f), (1.74, d), (2.2, e), (2.6, e), (3.1, hb), (3.4, hb), (4.0, e), (5.0, e)); p.plumes(t, 3, 7 * (1 - smooth((t - 2) / 2))); return p

# ================================================================ Nachtrag Endboss: drei weitere Angriffe je Form (Paket 10-endboss)
def seitenhoch(sg):   # aufgebäumt, die Pranke auf der Seite sg weit oben, Schwingen als Segel
    p = aufbaeumen(1.0); p.rot('Hips', 0, 0, -5 * sg); p.rot('Chest', 0, 8 * sg, -8 * sg); p.foot('FL' if sg > 0 else 'FR', (sg * 0.55, 3.0, 0.25), 55, 20); p.foot('FR' if sg > 0 else 'FL', (-sg * 0.35, 1.55, 0.6), 25, 10)
    p.neck([-6, -6, -4, 0], [-3 * sg] * 4); p.aim = (14, -10 * sg, 6 * sg, 1); p.rot('Jaw', 12); p.wings(44, 0.02, -14, -6); p.rot('Tail3', 0, -9 * sg); p.rot('Tail5', 0, -9 * sg); return p


def seitentief(sg, k=1.0):   # rammt diese Pranke in den Boden, das ganze Gewicht darauf
    p = niederschlag(0.9 * k); p.rot('Hips', 0, 5 * sg * k, 7 * sg * k); p.rot('Chest', 3 * k, -8 * sg * k, 9 * sg * k); p.foot('FL' if sg > 0 else 'FR', (sg * 0.15, 0, 1.05 * k), 0); p.foot('FR' if sg > 0 else 'FL', (-sg * 0.35, 0, 0.35 * k), 0)
    p.neck(0, [4 * sg] * 4); p.aim = (12, 8 * sg, -7 * sg, 1); p.rot('Jaw', 8); p.wings(-26 * k, 0.06, 20); p.rot('Tail2', 0, 10 * sg * k); p.rot('Tail4', 0, 12 * sg * k); return p


@clip('Cleave', 4.9, form='L')
def cleave(t):   # 12 Erdspalter: rechte Pranke bei 1,38 s, linke bei 2,58 s, beide bei 3,78 s; danach bebt der Körper nach
    b = aufbaeumen(1.12); b.wings(50, 0.0, -16, -8); b.aim = (-6, 0, 0, 1); b.rot('Jaw', 14); n = niederschlag(1.1)
    p = folge(t, (0, stand()), (0.4, niederschlag(0.35)), (0.95, seitenhoch(-1), 0.8), (1.14, seitenhoch(-1)), (1.38, seitentief(-1), 2.0), (1.62, seitentief(-1, 0.94)), (2.12, seitenhoch(1), 0.85), (2.34, seitenhoch(1)), (2.58, seitentief(1), 2.0), (2.82, seitentief(1, 0.94)), (3.32, b, 0.85), (3.54, b), (3.78, n, 2.0), (4.12, niederschlag(1.0)), (4.9, stand()))
    s = sum(np.exp(-(t - z) * 9) * np.sin((t - z) * 60) for z in (1.38, 2.58, 3.78) if t >= z); p.t['Hips'] = p.t['Hips'] + np.array([0, 0.045 * s, 0]); p.rot('Head', 2.2 * s, 0, 1.5 * s); return p


def skorpion(vor):
    """Schwanz wie ein Stachel über den Rücken gebogen; vor = 0 gespannt, 1 nach vorn geschnellt."""
    p = stand(); p.t['Hips'] = np.array([0, 0.02 - 0.1 * vor, -0.35 + 0.5 * vor]); p.rot('Hips', 9 + 5 * vor); p.rot('Spine', 3); p.rot('Chest', 7 + 4 * vor); p.neck([24, 14, 2, -6]); p.aim = (6 + 4 * vor, 0, 0, 1); p.rot('Jaw', 12 + 24 * vor); p.wings(4 - 10 * vor, 0.34, 46)
    g = np.array([38, 24, 16, 13, 12, 12, 12, 10]) * (1 - vor) + np.array([52, 38, 26, 20, 17, 14, 12, 8]) * vor
    for i in range(8): p.rot(f'Tail{i + 1}', float(g[i]))
    for f, sg in (('FL', 1), ('FR', -1)): p.foot(f, (sg * 0.28, 0, 0.3 + 0.15 * vor))
    return p


@clip('SpearCast', 2.7, form='L')
def spearcast(t):   # 13 Speerbann: der Schwanz biegt sich über den Rücken und schleudert die Speere bei 0,96 s nach vorn
    tief = stand(); tief.t['Hips'] = np.array([0, -0.22, 0.05]); tief.rot('Hips', -4); tief.neck([10, 6, 0, 0]); tief.aim = (6, 0, 0, 1); tief.wings(8, 0.42, 34)
    for i in range(8): tief.rot(f'Tail{i + 1}', 2, 9 * np.sin(i * 0.9))
    z = skorpion(0.0); q = np.sin(t * 40) * (0.55 < t < 0.8)
    for i in range(4, 9): z.rot(f'Tail{i}', 1.3 * q)
    return folge(t, (0, stand()), (0.26, tief), (0.62, z, 0.85), (0.80, z), (0.96, skorpion(1.0), 1.7), (1.16, skorpion(0.92)), (1.6, skorpion(0.35)), (2.7, stand()))


def huelle(z=0.0, k=1.0):   # in die Schwingen gehüllt, Kopf an der Brust
    p = stand(); p.t['Hips'] = np.array([0.012 * z, -0.72 * k + 0.012 * z, -0.1 * k]); p.rot('Hips', -4 * k); p.rot('Spine', 6 * k); p.rot('Chest', 9 * k + 0.4 * z); p.neck([34 * k, 32 * k, 22 * k, 10 * k + 0.6 * z], [2, 3, 3, 2]); p.aim = (64, 14, 0.8 * z, k); p.rot('Jaw', 2)
    p.wings(-16 + 0.8 * z, 0.52, -66, 22); s = 1.15 + 0.12 * abs(z); p.s['Throat'] = (s, s, s)
    for i in range(1, 9): p.rot(f'Tail{i}', 0, -20 if i > 1 else -10)
    for f, sg in (('FL', 1), ('FR', -1)): p.foot(f, (-sg * 0.08, 0, 0.25))
    return p


@clip('Shell', 5.4, form='L')
def shell(t):   # 14 Obsidianpanzer: hüllt sich bis 1,08 s ein, das Zittern wächst bis 4,9 s
    a = stand(); a.t['Hips'] = np.array([0, 0.02, -0.25]); a.rot('Hips', -14); a.rot('Chest', -10); a.neck([-10, -10, -8, -4]); a.aim = (-30, 0, 0, 1); a.rot('Jaw', 36); a.wings(48, 0.0, 4)
    for f, sg in (('FL', 1), ('FR', -1)): a.foot(f, (sg * 0.25, 0.5, 0.2), 40, 30)
    z = np.sin(t * 37) * key(t, (1.0, 0), (1.6, 0.35), (3.6, 0.9), (4.9, 2.2), (5.4, 2.4)); b = np.sin(t * 2.4) * 0.03; h = huelle(z); h.t['Hips'] = h.t['Hips'] + np.array([0, b, 0]); return folge(t, (0, stand()), (0.42, a), (0.6, a), (1.08, h, 1.2), (5.4, h))


@clip('ShellBurst', 2.2, form='L')
def shellburst(t):   # 16 Panzer platzt: Schwingen sprengen auf, Schrei
    s = aufbaeumen(1.0); q = np.sin(t * 42) * (0.2 < t < 1.2); s.aim = (-34 + 0.8 * q, 8 * np.sin(t * 4), 0, 1); s.rot('Jaw', 22 + 1.6 * q); s.wings(46 + 4 * np.sin(t * 9), 0.0, -14); w = 1.35; s.s['Throat'] = (w, w, w)
    return folge(t, (0, huelle(1.0)), (0.16, s, 0.6), (1.15, s), (1.5, niederschlag(0.8), 1.4), (1.7, niederschlag(0.7)), (2.2, stand()))


@clip('SpiritCall', 4.6, form='P')
def spiritcall(t):   # 18 Geisterschwarm: sammelt Glut unter den Schwingen, wirft sie bei 1,08 s auf, die Geister lösen sich bis 3,4 s
    a = luft(0, 1.25, 0.0, -10.0); a.wings(-30, 0.16, -40, 16); a.neck([26, 24, 16, 8]); a.aim = (52, 0, 0, 1); a.rot('Jaw', 0); a.t['Hips'] = np.array([0, -0.3, 0.1])
    o = luft(0, 1.25, 0.0, -36.0); w = np.sin(W2 * (t - 1.08) / 0.78); o.wings(40 + 9 * w, 0.0, -4, -6 + 5 * w); o.neck([-12, -12, -10, -5], [3 * np.sin(t * 2.7)] * 4); o.aim = (-36 + 4 * w, 14 * np.sin(t * 2.7), 0, 1); o.rot('Jaw', 40 + 1.5 * np.sin(t * 44)); o.t['Hips'] = np.array([0, 0.42 + 0.14 * w, -0.1]); s = 1.35; o.s['Throat'] = (s, s, s)
    for k, sg in (('FL', 1), ('FR', -1)): o.foot(k, (sg * 0.5, 0.9, 0.55), 20, 0)
    for i in range(1, 9): o.rot(f'Tail{i}', 0, 5 * np.sin(t * 4 - 0.7 * i))
    p = folge(t, (0, luft(t)), (0.6, a), (0.84, a), (1.08, o, 1.5), (3.4, o), (4.1, luft(t)), (4.6, luft(t))); p.plumes(t, 6, 9, 3); return p


@clip('Eclipse', 5.8, form='P')
def eclipse(t):   # 19 Sonnenfinsternis: stemmt die Sonne über sich und reißt sie bei 4,14 s mit den Schwingen herab
    z = np.sin(t * 36) * key(t, (0.6, 0), (2.0, 0.4), (3.98, 1.6), (4.1, 0)); w = np.sin(W2 * t / 1.7); h = luft(0, 1.25, 0.0, -40.0); h.t['Hips'] = np.array([0.012 * z, 0.35 + 0.08 * w, -0.2]); h.wings(58 + 4 * w + 0.6 * z, 0.06, -10 + 3 * w, -8); h.neck([-14, -16, -14, -8]); h.aim = (-66 + 0.8 * z, 0, 0, 1); h.rot('Jaw', 18 + 6 * w); s = 1.25 + 0.05 * w; h.s['Throat'] = (s, s, s)
    for k, sg in (('FL', 1), ('FR', -1)): h.foot(k, (sg * 0.35, 1.9, 0.3), 10, -10)
    for i in range(1, 9): h.rot(f'Tail{i}', 6 if i < 4 else 2, 4 * np.sin(t * 2.2 - 0.6 * i))
    r = luft(0, 1.25, 0.0, -8.0); r.wings(-46, 0.0, -16, 18); r.neck([14, 14, 10, 4]); r.aim = (34, 0, 0, 1); r.rot('Jaw', 44); r.t['Hips'] = np.array([0, -0.35, 0.3]); r.s['Throat'] = (1.35, 1.35, 1.35)
    p = folge(t, (0, luft(t)), (0.75, h), (3.94, h), (4.14, r, 1.6), (4.5, r), (5.2, luft(t)), (5.8, luft(t))); p.plumes(t, 4, 7, 2); return p


def schwinge(sg, vor):   # eine Schwinge als Klinge: vor = 0 weit ausgeholt, 1 quer nach vorn durchgezogen
    p = stand(); s = 'L' if sg > 0 else 'R'; o = 'R' if sg > 0 else 'L'; p.t['Hips'] = np.array([0.12 * sg * vor, -0.12 - 0.12 * vor, -0.3 + 0.65 * vor]); p.rot('Hips', -8 + 10 * vor, (18 - 36 * vor) * sg); p.rot('Spine', 0, (8 - 18 * vor) * sg); p.rot('Chest', -4 + 8 * vor, (12 - 30 * vor) * sg, (-10 + 22 * vor) * sg)
    p.neck([4 + 6 * vor, 4 + 4 * vor, 0, 0], [(-6 + 9 * vor) * sg] * 4); p.aim = (8, 0, 6 * sg * (1 - 2 * vor), 1); p.rot('Jaw', 14 + 22 * vor)
    p.flap[s], p.fold[s], p.sweep[s], p.twist[s] = (52, 0.02, 34, -14) if vor < 0.5 else (4, 0.0, -66, 24); p.flap[o], p.fold[o], p.sweep[o], p.twist[o] = (10, 0.45, 24, 0) if vor < 0.5 else (26, 0.3, 40, 0)
    p.foot('FL' if sg > 0 else 'FR', (sg * 0.2, 0, 0.75 * vor), 0); p.rot('Tail2', 0, (14 - 26 * vor) * sg); p.rot('Tail4', 0, (12 - 22 * vor) * sg); return p


@clip('WingBlades', 3.6, form='P')
def wingblades(t):   # 20 Flammensicheln: rechte Schwinge 0,78 s, linke 1,50 s, beide über Kreuz 2,34 s
    a = stand(); a.t['Hips'] = np.array([0, -0.05, -0.4]); a.rot('Hips', -26); a.rot('Chest', -14); a.neck([2, 0, -4, 2]); a.aim = (6, 0, 0, 1); a.rot('Jaw', 16); a.wings(54, 0.02, 30, -14); a.rot('Tail1', 12); a.rot('Tail2', 8)
    b = stand(); b.t['Hips'] = np.array([0, -0.32, 0.5]); b.rot('Hips', 4); b.rot('Chest', 6); b.neck([18, 13, 5, 0]); b.aim = (4, 0, 0, 1); b.rot('Jaw', 42); b.wings(-4, 0.0, -72, 26); b.rot('Tail1', 6)
    for f, sg in (('FL', 1), ('FR', -1)): a.foot(f, (sg * 0.35, 1.6, 0.25), 45, 40); b.foot(f, (sg * 0.3, 0, 0.7))
    return folge(t, (0, stand()), (0.52, schwinge(-1, 0)), (0.62, schwinge(-1, 0)), (0.78, schwinge(-1, 1), 1.6), (0.94, schwinge(-1, 1)), (1.26, schwinge(1, 0)), (1.34, schwinge(1, 0)), (1.50, schwinge(1, 1), 1.6), (1.66, schwinge(1, 1)), (2.06, a), (2.16, a), (2.34, b, 1.6), (2.62, b), (3.6, stand()))


def sample(fps=FPS, form='L'):
    REACH[0] = 1.03 if form == 'L' else 1.34
    out = []
    for name, dur, loop, fn, fo in CLIPS:
        if form not in fo: continue
        n = int(round(dur * fps)) + 1; ts = np.linspace(0, dur, n); rot = {}; pos = {}; scl = {}; frames = []
        for t in ts:
            tt = 0.0 if loop and t == ts[-1] else float(t); p = fn(tt)
            if form == 'P' and 'PlumeL1' not in p.r: p.plumes(tt, W2 * (max(1, round(dur / 1.6)) / dur if loop else 0.6), 7)
            L, T, WR, WP = p.solve(); frames.append((WR, WP, p.s, L, T, p.air))
        for i, (b, _, _) in enumerate(BONES):
            qs = np.array([quat(f[3][i]) for f in frames])
            for k in range(1, n):
                if qs[k] @ qs[k - 1] < 0: qs[k] = -qs[k]
            rot[b] = qs if np.ptp(qs, 0).max() > 1e-4 else qs[[0, -1]]
            tr = np.array([f[4][i] for f in frames])
            if np.ptp(tr, 0).max() > 1e-5 or np.abs(tr[0] - (HD[i] - (HD[PAR[i]] if PAR[i] >= 0 else 0))).max() > 1e-5: pos[b] = tr
        ss_ = np.array([f[2].get('Throat', (1, 1, 1)) for f in frames], float); scl['Throat'] = ss_
        out.append(dict(name=name, dur=dur, loop=loop, times=ts, rot=rot, pos=pos, scl=scl, frames=frames))
    return out


def skinned(teil_V, idx, w, frame):
    """Verformte Ecken in Weltlage (für Prüfungen)."""
    WR, WP, S = frame[:3]; out = np.zeros_like(teil_V)
    for k in range(4):
        for b in np.unique(idx[:, k]):
            m = (idx[:, k] == b) & (w[:, k] > 0)
            if not m.any(): continue
            v = teil_V[m] - HD[b]
            if BONES[b][0] in S: v = v * np.asarray(S[BONES[b][0]])
            out[m] += w[m, k][:, None] * (v @ WR[b].T + WP[b])
    return out

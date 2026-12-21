"""Bewegungen von Azgoroth. Rumpf, Hals, Schwanz und Flügel vorwärts, Beine per inverser Kinematik (Füße bleiben am Boden).
Zeiten in Sekunden Clipzeit; das Spiel spielt Angriffe mit Rate 1,2 ab, Treffer liegen also bei Ausholzeit x 1,2."""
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
            if self.floor and nm.startswith('Tail'):   # Schwanz legt sich auf den Boden statt hindurch
                k = int(nm[4:]); off = (HD[i + 1] if k < 8 else TAIL_TIP) - HD[i]; v = WR[i] @ off; ln = np.linalg.norm(v); lo = TAIL_R[k] + 0.03 + self.air
                if WP[i][1] + v[1] < lo:
                    y = np.clip(lo - WP[i][1], -0.98 * ln, 0.98 * ln); hz = np.array([v[0], 0, v[2]]); hz = unit(hz) * np.sqrt(ln * ln - y * y); w = np.array([hz[0], y, hz[2]])
                    ax = np.cross(v, w); sn = np.linalg.norm(ax)
                    if sn > 1e-9: WR[i] = aa(ax, np.degrees(np.arctan2(sn, v @ w))) @ WR[i]; L[i] = WR[p].T @ WR[i]
            if self.floor and nm[:-1] == 'Wing':   # Flügel anheben, bis alle Fingerspitzen über dem Boden sind
                s = nm[-1]; sg = 1 if s == 'L' else -1; lf = self.r[f'WingFore{s}']; lh = self.r[f'WingHand{s}']; f0 = IDX['WingFore' + s]; h0 = IDX['WingHand' + s]
                pts = [(np.array(q) * [sg, 1, 1] * 1.03 - HD[h0], self.r[f'Finger{k + 1}{s}']) for k, q in enumerate(FINGER_TIPS)]
                def low(d):
                    R = WR[p] @ RY(sg * self.sweep[s]) @ RZ(sg * (self.flap[s] + d)) @ RX(self.twist[s]) @ aa(WING[s][0], np.sign(WING[s][1][0]) * 34 * self.fold[s])
                    e = WP[i] + R @ (HD[f0] - HD[i]); Rf = R @ lf; w = e + Rf @ (HD[h0] - HD[f0]); Rh = Rf @ lh
                    return min([w[1]] + [(w + Rh @ Fk @ q)[1] for q, Fk in pts]) - 0.06 - self.air, R
                m, R = low(0.0)
                if m < 0:
                    a_, b_ = 0.0, 80.0
                    for _ in range(14):
                        c_ = (a_ + b_) / 2; m, R = low(c_); a_, b_ = (c_, b_) if m < 0 else (a_, c_)
                    WR[i] = low(b_)[1]; L[i] = WR[p].T @ WR[i]
            leg = {'Arm': ('F', ('Arm', 'Fore', 'Hand', 'Fingers')), 'Thigh': ('H', ('Thigh', 'Shin', 'Foot', 'Toes'))}.get(nm[:-1])
            if leg is None: continue
            s = nm[-1]; a, b, c, d = (IDX[x + s] for x in leg[1]); ft = self.feet[leg[0] + s]
            goal = HD[d] + ft['o']; RF = RX(ft['pitch']); ank = goal + RF @ (HD[c] - HD[d])
            l1 = np.linalg.norm(HD[b] - HD[a]); l2 = np.linalg.norm(HD[c] - HD[b]); v = ank - WP[a]; dd = np.clip(np.linalg.norm(v), abs(l1 - l2) + 0.02, (l1 + l2) * 0.998); u = unit(v)
            u0 = unit(HD[c] - HD[a]); pole0 = HD[b] - HD[a]; pole0 = unit(pole0 - u0 * (pole0 @ u0)); pole = WR[p] @ pole0; pole = unit(pole - u * (pole @ u))
            x = (l1 * l1 - l2 * l2 + dd * dd) / (2 * dd); h = np.sqrt(max(0, l1 * l1 - x * x)); kn = WP[a] + u * x + pole * h; an = WP[a] + u * dd
            nr, nn = np.cross(u0, pole0), np.cross(u, pole); B = lambda q, m: np.stack([q, m, np.cross(q, m)], 1)
            R1 = B(unit(kn - WP[a]), nn) @ B(unit(HD[b] - HD[a]), nr).T; R2 = B(unit(an - kn), nn) @ B(unit(HD[c] - HD[b]), nr).T
            L[a] = WR[p].T @ R1; WR[a] = R1; L[b] = R1.T @ R2; L[c] = R2.T @ RF; L[d] = RF.T @ RX(ft['toe'])
        return L, T, WR, WP


CLIPS = []


def clip(name, dur, loop=False):
    def deco(fn): CLIPS.append((name, dur, loop, fn)); return fn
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


@clip('Attack', 1.7)
def attack(t):   # 0 Hieb: Prankenschlag mit Biss, Treffer bei 0,78 s
    p = base(0, 1); q = key(t, (0, 0), (0.5, 1), (0.6, 1), (0.8, -1), (1.02, -0.8), (1.6, 0)); w = max(q, 0); h = max(-q, 0)
    p.t['Hips'] = np.array([0.12 * h - 0.05 * w, -0.06 + 0.03 * w - 0.14 * h, -0.42 * w + 0.6 * h]); p.rot('Hips', -9 * w + 5 * h, -5 * w + 7 * h); p.rot('Spine', -7 * w + 3 * h, -7 * w + 9 * h); p.rot('Chest', -8 * w + 5 * h, -9 * w + 13 * h, 9 * w - 9 * h)
    pw = key(t, (0, (0, 0, 0)), (0.28, (-0.25, 0.8, 0.0)), (0.55, (-0.75, 2.0, 0.3)), (0.7, (0.1, 1.6, 1.55)), (0.8, (1.0, 0.75, 1.75)), (0.98, (1.25, 0.12, 1.1)), (1.1, (1.1, 0.0, 0.8)), (1.35, (0.5, 0.3, 0.4)), (1.6, (0, 0, 0)))
    p.foot('FR', pw, key(t, (0, 0), (0.5, 60), (0.7, -35), (0.82, -10), (1.0, 0), (1.3, 30), (1.6, 0)), key(t, (0, 0), (0.5, 70), (0.68, -45), (0.82, 25), (1.0, 0), (1.7, 0)))
    p.neck([-13 * w + 17 * h, -12 * w + 13 * h, -6 * w + 6 * h, 6 * w - 2 * h], [-4 * w + 4 * h] * 4); p.rot('Head', 14 * w - 24 * h, 0, 8 * h); p.rot('Jaw', key(t, (0, 0), (0.45, 16), (0.68, 38), (0.8, 30), (0.88, 2), (1.2, 8), (1.7, 0)))
    p.aim = (6 * w + 24 * h, -6 * w + 20 * h, 10 * h, key(t, (0, 0), (0.4, 1), (1.05, 1), (1.6, 0)))
    p.wings(-4 + 26 * w - 12 * h, 0.55 - 0.25 * w - 0.2 * h, 14 - 10 * w + 6 * h); p.tail(t * 3, 5, 2.0, 0.6); p.rot('Tail2', 0, 10 * w - 14 * h); p.rot('Tail4', 0, 8 * w - 12 * h); return p


@clip('Leap', 2.7)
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


@clip('Volley', 2.4)
def volley(t):   # 2 Glutbälle: Stöße bei 0,96 s und 1,62 s (zweite Salve ab Phase 2)
    p = base(0, 1); a = key(t, (0, 0), (0.78, 1), (0.86, 1), (0.98, -1), (1.12, -0.7), (1.42, 0.65), (1.5, 0.65), (1.63, -1), (1.8, -0.7), (2.35, 0)); w, h = max(a, 0), max(-a, 0); g = key(t, (0, 0), (0.8, 1), (0.94, 1.15), (1.08, 0.25), (1.45, 1), (1.6, 1.1), (1.76, 0.2), (2.3, 0))
    p.t['Hips'] = np.array([0, -0.06 + 0.02 * w - 0.12 * h, -0.28 * w + 0.22 * h]); p.rot('Hips', -8 * w + 3 * h); p.rot('Chest', -11 * w + 6 * h); p.neck([-15 * w + 15 * h, -14 * w + 14 * h, -8 * w + 8 * h, 5 * w + 2 * h]); p.rot('Head', 24 * w - 24 * h); p.rot('Jaw', 10 * w + 40 * h); p.aim = (12 * w - 9 * h + 4, 0, 0, key(t, (0, 0), (0.4, 1), (1.85, 1), (2.35, 0)))
    s = 1 + 0.3 * g; p.s['Throat'] = (s, s, s * 1.1); p.wings(-4 + 20 * w - 8 * h, 0.55 - 0.3 * w - 0.12 * h, 14 - 8 * w); p.tail(t * 2, 5, 1.8, 0.6); return p


@clip('Roar', 2.2)
def roar(t):   # 3 Ruf, Eruption, Meteore: steht bei 0,55 s aufgebäumt, brüllt bis 1,2 s (Wirkung bei 1,08 bis 1,56 s), stampft bei 1,45 s auf
    t = float(np.interp(t, [0, 0.55, 1.2, 1.45, 2.2], [0, 0.95, 2.0, 2.32, 3.2]))
    p = base(0, 1); r = key(t, (0, 0), (0.25, -0.22), (0.95, 1), (2.0, 1), (2.3, -0.28), (2.55, -0.18), (3.15, 0)); u, d = max(r, 0), max(-r, 0); j = key(t, (0, 0), (0.75, 0.15), (1.0, 1), (2.05, 1), (2.35, 0.5), (2.9, 0)); sh = j * np.sin(t * 46) * 0.8
    p.t['Hips'] = np.array([0, -0.06 - 0.12 * u - 0.55 * d, -0.3 * u + 0.15 * d]); p.rot('Hips', -31 * u + 8 * d); p.rot('Spine', -9 * u); p.rot('Chest', -10 * u + 6 * d + sh * 0.5)
    for k, sg in (('FL', 1), ('FR', -1)): p.foot(k, key(t, (0, (0, 0, 0)), (0.3, (0, 0, 0)), (0.62, (sg * 0.2, 1.0, 0.1)), (0.98, (sg * 0.5, 2.15, 0.35)), (2.0, (sg * 0.45, 2.05, 0.45)), (2.3, (sg * 0.15, 0, 0.35)), (2.75, (sg * 0.12, 0, 0.3)), (2.9, (sg * 0.05, 0.14, 0.12)), (3.08, (0, 0, 0))), key(t, (0.3, 0), (0.7, 60), (1.0, 38), (2.0, 34), (2.24, -12), (2.32, 0)), key(t, (0.3, 0), (0.7, 75), (1.0, -10), (2.0, -14), (2.3, 0)) + 6 * j * np.sin(t * 9 + sg))
    p.neck([8 * u + 14 * d + sh, 3 * u + 8 * d, -4 * u, -6 * u]); p.rot('Head', key(t, (0, 0), (0.9, 6), (1.05, 4), (1.6, 16), (2.05, 18), (2.32, -26), (3.1, 0)) + sh, 7 * j * np.sin(t * 3.2)); p.rot('Jaw', 44 * j + sh); s = 1 + 0.35 * j; p.s['Throat'] = (s, s, s)
    p.aim = (key(t, (0, 4), (0.95, -30), (1.5, -14), (2.05, -10), (2.34, -2), (3.1, 4)) + sh, 8 * j * np.sin(t * 3.2), 0, key(t, (0, 0), (0.5, 1), (2.6, 1), (3.1, 0)))
    p.wings(-4 + 36 * u - 26 * d + 5 * j * np.sin(t * 7), key(t, (0, 0.55), (0.9, 0.0), (2.4, 0.0), (3.1, 0.55)), key(t, (0, 14), (0.95, -12), (2.0, -12), (2.4, 4), (3.1, 14)), -6 * u); p.tail(t * 2, 5, 1.8, 0.6, lift=13 * u + 2 * d); return p


@clip('Breath', 4.0)
def breath(t):   # 4 Feueratem: atmet bis 1,26 s ein, speit bis 3,3 s
    p = base(0, 1); w = key(t, (0, 0), (1.0, 1), (1.14, 1), (1.3, 0)); f = key(t, (1.12, 0), (1.34, 1), (3.25, 1), (3.8, 0)); sh = f * np.sin(t * 38)
    p.t['Hips'] = np.array([0, -0.06 + 0.04 * w - 0.2 * f, -0.4 * w + 0.12 * f]); p.rot('Hips', -10 * w + 4 * f); p.rot('Spine', -5 * w); p.rot('Chest', -12 * w + 7 * f + 0.4 * sh)
    p.neck([-17 * w + 20 * f, -15 * w + 19 * f, -8 * w + 12 * f, 6 * w + 2 * f + 0.4 * sh], [0, 1.5 * f * np.sin(t * 2.6), 2 * f * np.sin(t * 2.6), 0]); p.rot('Head', 26 * w - 44 * f + 0.6 * sh, 1.5 * f * np.sin(t * 2.6)); p.rot('Jaw', 8 * w + 43 * f + 0.8 * sh); p.aim = (14 * w - 10 * f + 0.7 * sh, 4 * f * np.sin(t * 2.6), 0, key(t, (0, 0), (0.5, 1), (3.35, 1), (3.9, 0))); g = 1 + 0.25 * w + 0.4 * f + 0.05 * sh; p.s['Throat'] = (g, g, g * 1.1)
    p.wings(-4 + 22 * w + 14 * f + 2 * f * np.sin(t * 9), 0.55 - 0.35 * w - 0.33 * f, 14 - 12 * w - 4 * f)
    for k, sg in (('FL', 1), ('FR', -1)): st = key(t, (1.05, 0), (1.3, 1), (3.35, 1), (3.75, 0)); p.foot(k, (sg * 0.18 * st, 0.16 * np.sin(np.pi * smooth((t - 1.05) / 0.25)) + 0.16 * np.sin(np.pi * smooth((t - 3.35) / 0.4)), 0.3 * st))
    p.tail(t * 2, 5, W2 / 4, 0.6); return p


@clip('Hit', 0.6)
def hit(t):
    p = base(0, 1); h = key(t, (0, 0), (0.12, 1), (0.25, 0.8), (0.6, 0)); p.t['Hips'] = np.array([0.04 * h, -0.06 - 0.12 * h, -0.2 * h]); p.rot('Chest', -5 * h, 5 * h, 4 * h); p.neck([-9 * h, -10 * h, -6 * h, 5 * h], [5 * h] * 4); p.rot('Head', 13 * h, 9 * h, 11 * h); p.rot('Jaw', 24 * h); p.wings(-4 + 15 * h, 0.55 - 0.13 * h, 14); p.tail(t * 6, 6 * h, 2, 0.6); return p


@clip('Death', 2.8)
def death(t):   # bäumt sich auf, bricht vorn ein, sinkt zu Boden; ab 1,5 s löst das Spiel den Körper auf
    p = base(0, 1); u = key(t, (0, 0), (0.42, 1), (0.6, 1), (1.05, 0)); c = key(t, (0.6, 0), (1.25, 1)); c2 = key(t, (0.85, 0), (1.6, 1)); st = np.exp(-max(0, t - 1.6) * 3) * np.sin(max(0, t - 1.6) * 14) * 0.03
    p.t['Hips'] = np.array([0.2 * c2, -0.06 - 0.05 * u - 1.02 * c2 + st, -0.15 * u + 0.25 * c]); p.rot('Hips', -14 * u + 6 * c * (1 - c2) + 2 * c2, 4 * c2, -9 * c2); p.rot('Chest', -9 * u + 7 * c - 4 * c2, 0, -4 * c2)
    p.neck([-6 * u + 30 * c + 5 * c2, -8 * u + 18 * c + 6 * c2, -8 * u + 4 * c - 2 * c2, -6 * c2], [6 * c, 7 * c, 8 * c, 6 * c]); p.rot('Head', 18 * u); p.rot('Jaw', 40 * u + 12 * c * (1 - c2) + 9 * c2); p.aim = (22 * c * (1 - c2) + 5 * c2, 26 * c, 14 * c2, c); s = 1 + 0.3 * u - 0.55 * c2; p.s['Throat'] = (s, s, s)
    for k, sg in (('FL', 1), ('FR', -1)): p.foot(k, (sg * 0.55 * c2, 0.55 * u * (1 - c) * (0.4 if sg > 0 else 1), 0.5 * c2 + 0.1 * u), 45 * u * (1 - c), 30 * u * (1 - c))
    for k, sg in (('HL', 1), ('HR', -1)): p.foot(k, (sg * 0.5 * c2, 0, 0.35 * c2))
    p.wings(-4 + 34 * u - 44 * c2, 0.55 - 0.45 * u - 0.3 * c2, 14 - 8 * u + 14 * c2); p.flap['R'] += 5 * c2; p.tail(t * 2, 6 * (1 - c2), 2, 0.6, lift=4 * u + 1 * c2)
    for i in range(3, 9): p.rot(f'Tail{i}', -1.2 * c2)
    return p


def sample(fps=FPS):
    out = []
    for name, dur, loop, fn in CLIPS:
        n = int(round(dur * fps)) + 1; ts = np.linspace(0, dur, n); rot = {}; pos = {}; scl = {}; frames = []
        for t in ts:
            p = fn(0.0 if loop and t == ts[-1] else float(t)); L, T, WR, WP = p.solve(); frames.append((WR, WP, p.s, L, T, p.air))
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

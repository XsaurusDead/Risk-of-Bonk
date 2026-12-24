"""Skelette der beiden neuen Drachen in Ruhelage (Meter, Y oben, Blick +Z, Füße auf y = 0, Flügel flach ausgebreitet). Alle Knochen ohne Drehung.
L = linke Körperseite (+X), R = rechte. Lavadrache und Phönix haben eigene Maße, aber dieselben Grundknochen; der Phönix trägt zusätzliche."""
import numpy as np
LID = np.array([.6, 0, -.8])   # Drehachse des linken Augenlids


class Skelett:
    def __init__(self): self.B = []; self.I = {}
    def neu(self, name, ort, eltern=None): self.I[name] = len(self.B); self.B.append((name, np.asarray(ort, float), eltern))
    def paar(self, name, ort, eltern, mitte=False):
        for s, sg in (('L', 1), ('R', -1)): self.neu(name + s, np.array(ort, float) * [sg, 1, 1], eltern if mitte else eltern + s)
    def fertig(self):
        self.N = [b[0] for b in self.B]; self.H = np.array([b[1] for b in self.B]); self.P = [self.I[b[2]] if b[2] else -1 for b in self.B]; return self
    def __getitem__(self, n): return self.H[self.I[n]].copy()


def finger(hand, spitzen, wo=0.5, bauch=0.10):
    """Fingerstrahlen des Flügels: je Finger (Ansatz, Mittelgelenk, Spitze) mit leichtem Bogen in der Flügelfläche."""
    out = []
    for p in spitzen: p = np.array(p, float); d = p - hand; q = np.array([d[2], 0, -d[0]]); q = q / np.linalg.norm(q); out.append((hand + d * 0.03, hand + d * wo - q * bauch * np.linalg.norm(d) * (1 if d[2] < 0 else -1), p))
    return out


def lava():
    s = Skelett(); s.neu('Root', (0, 0, 0)); s.neu('Hips', (0, 2.38, -1.45), 'Root'); s.neu('Spine', (0, 2.46, -0.7), 'Hips'); s.neu('Spine2', (0, 2.54, 0.05), 'Spine'); s.neu('Chest', (0, 2.68, 0.8), 'Spine2')
    hals = [(0, 2.92, 1.52), (0, 3.30, 1.98), (0, 3.74, 2.26), (0, 4.16, 2.46), (0, 4.50, 2.74)]
    for i, p in enumerate(hals): s.neu(f'Neck{i + 1}', p, 'Chest' if i == 0 else f'Neck{i}')
    s.neu('Head', (0, 4.70, 3.06), 'Neck5'); h = s.B[-1][1]
    s.neu('Jaw', h + [0, -0.13, 0.10], 'Head'); s.neu('Throat', h + [0, -0.10, 0.62], 'Head'); s.neu('Tongue1', h + [0, -0.22, 0.38], 'Jaw'); s.neu('Tongue2', h + [0, -0.33, 0.72], 'Tongue1')
    s.neu('Kehle', (0, 4.12, 2.86), 'Neck5'); s.neu('Brust', (0, 2.05, .85), 'Chest')   # nur zum Aufblähen: Kehle vor dem Feuer, Brustkorb beim Atmen
    s.paar('Lid', h + [0.215, 0.185, 0.425], 'Head', True)
    tz = np.linspace(-2.25, -8.75, 11); ty = np.interp(tz, [-9.5, -5, -2.2], [1.98, 2.12, 2.36]); s.schwanz = [np.array([0, y, z]) for y, z in zip(ty, tz)]
    for i in range(10): s.neu(f'Tail{i + 1}', s.schwanz[i], 'Hips' if i == 0 else f'Tail{i}')
    s.paar('Clav', (0.42, 2.78, 0.95), 'Chest', True); s.paar('Arm', (0.80, 2.36, 1.02), 'Clav'); s.paar('Fore', (0.98, 1.38, 0.62), 'Arm'); s.paar('Hand', (1.02, 0.40, 1.06), 'Fore'); s.paar('Fingers', (1.04, 0.16, 1.36), 'Hand')
    s.paar('Thigh', (0.62, 2.22, -1.35), 'Hips', True); s.paar('Shin', (1.02, 1.42, -0.72), 'Thigh'); s.paar('Foot', (1.04, 0.72, -1.72), 'Shin'); s.paar('Toes', (1.06, 0.17, -1.26), 'Foot')
    s.paar('Wing', (0.50, 3.10, 0.72), 'Chest', True); s.paar('WingFore', (2.05, 3.42, -0.28), 'Wing'); s.paar('WingHand', (4.15, 3.52, 0.95), 'WingFore')
    s.hand = np.array([4.15, 3.52, 0.95]); s.spitzen = [(8.75, 3.46, -0.35), (8.05, 3.42, -2.55), (6.35, 3.38, -4.15), (4.25, 3.34, -4.55)]; s.finger = finger(s.hand, s.spitzen)
    for k, (a, m, e) in enumerate(s.finger): s.paar(f'Finger{k + 1}', a, 'WingHand'); s.paar(f'Finger{k + 1}b', m, f'Finger{k + 1}')
    return s.fertig()


def phoenix():
    """Phönixdrache: schlanker, höher, vier Schwingen, Federkrone, fünf Pfauenschweife, Sonnenrad hinter dem Kopf."""
    s = Skelett(); s.neu('Root', (0, 0, 0)); s.neu('Hips', (0, 2.58, -1.15), 'Root'); s.neu('Spine', (0, 2.68, -.50), 'Hips'); s.neu('Spine2', (0, 2.80, .15), 'Spine'); s.neu('Chest', (0, 2.98, .78), 'Spine2')
    hals = [(0, 3.26, 1.34), (0, 3.70, 1.70), (0, 4.20, 1.92), (0, 4.70, 2.06), (0, 5.10, 2.30)]
    for i, p in enumerate(hals): s.neu(f'Neck{i + 1}', p, 'Chest' if i == 0 else f'Neck{i}')
    s.neu('Head', (0, 5.33, 2.62), 'Neck5'); h = s.B[-1][1]
    s.neu('Jaw', h + [0, -0.12, 0.09], 'Head'); s.neu('Throat', h + [0, -0.09, 0.55], 'Head'); s.neu('Tongue1', h + [0, -0.19, 0.32], 'Jaw'); s.neu('Tongue2', h + [0, -0.28, 0.60], 'Tongue1')
    s.neu('Kehle', (0, 4.72, 2.42), 'Neck5'); s.neu('Brust', (0, 2.35, .85), 'Chest'); s.paar('Lid', h + [.185, .16, .365], 'Head', True)
    tz = np.linspace(-1.85, -6.55, 11); ty = np.interp(tz, [-6.6, -4, -1.8], [2.13, 2.23, 2.50]); s.schwanz = [np.array([0, y, z]) for y, z in zip(ty, tz)]
    for i in range(10): s.neu(f'Tail{i + 1}', s.schwanz[i], 'Hips' if i == 0 else f'Tail{i}')
    s.paar('Clav', (.36, 3.05, .92), 'Chest', True); s.paar('Arm', (.66, 2.62, 1.0), 'Clav'); s.paar('Fore', (.86, 1.62, .60), 'Arm'); s.paar('Hand', (.90, .50, 1.02), 'Fore'); s.paar('Fingers', (.92, .16, 1.32), 'Hand')
    s.paar('Thigh', (.50, 2.42, -1.08), 'Hips', True); s.paar('Shin', (.86, 1.56, -.48), 'Thigh'); s.paar('Foot', (.88, .80, -1.52), 'Shin'); s.paar('Toes', (.90, .17, -1.06), 'Foot')
    s.paar('Wing', (.44, 3.42, .68), 'Chest', True); s.paar('WingFore', (1.80, 3.74, -.24), 'Wing'); s.paar('WingHand', (3.70, 3.86, .92), 'WingFore')
    s.hand = np.array([3.70, 3.86, .92]); s.spitzen = [(7.95, 3.80, .05), (7.55, 3.76, -2.05), (6.30, 3.72, -3.60), (4.55, 3.68, -4.30)]; s.finger = finger(s.hand, s.spitzen, bauch=.05)
    for k, (a, m, e) in enumerate(s.finger): s.paar(f'Finger{k + 1}', a, 'WingHand'); s.paar(f'Finger{k + 1}b', m, f'Finger{k + 1}')
    s.paar('PlumeA', (1.12, 3.58, .22), 'Wing'); s.paar('PlumeB', (2.75, 3.80, .34), 'WingFore')   # Schulter- und Armschwingen: falten sich eigens ein
    s.paar('PlumeW1', (.36, 2.90, -1.10), 'Hips', True); s.paar('PlumeW2', (1.45, 3.05, -1.62), 'PlumeW1'); s.paar('PlumeW3', (2.75, 3.10, -1.30), 'PlumeW2')   # zweites Schwingenpaar
    s.neu('PlumeC1', h + [0, .24, -.02], 'Head'); s.neu('PlumeC2', h + [0, .60, -.52], 'PlumeC1'); s.paar('PlumeD', h + [.20, .14, -.12], 'Head', True)
    s.neu('PlumeRad', h + [0, .47, -.50], 'Head'); s.schweif = {}
    for k, (el, p, q, l) in enumerate((('Tail10', (0, 2.13, -6.45), (0, 0, -1), 5.6), ('Tail9', (.05, 2.15, -6.0), (.17, .03, -1), 4.7), ('Tail7', (.10, 2.17, -5.1), (.36, .05, -1), 3.9))):
        d = np.array(q, float); d /= np.linalg.norm(d); g = [np.array(p) + d * l * j / 5 for j in range(6)]; s.schweif[k] = g
        for j in range(5):
            if k == 0: s.neu(f'PlumeT0_{j + 1}', g[j], el if j == 0 else f'PlumeT0_{j}')
            else: s.paar(f'PlumeT{k}_{j + 1}', g[j], el if j == 0 else f'PlumeT{k}_{j}', j == 0)
    return s.fertig()


def federketten(S, Kette):
    """Weiche Ketten des Phönix: Schweife und Krone."""
    out = [Kette([f'PlumeT0_{j + 1}' for j in range(5)], S.schweif[0][5], hz=(1.5, .8), d=.55, masse=.5, wind=.10, boden=(.5, .06), last=.35)]
    for k in (1, 2):
        for sf, sg in (('L', 1), ('R', -1)): out.append(Kette([f'PlumeT{k}_{j + 1}{sf}' for j in range(5)], S.schweif[k][5] * [sg, 1, 1], hz=(1.6 + .1 * k, .85), d=.55, masse=.5, wind=.10, boden=(.5, .06), last=.35))
    k = S['PlumeC2'] + (S['PlumeC2'] - S['PlumeC1']); out.append(Kette(['PlumeC1', 'PlumeC2'], k, hz=(4.2, 3.0), d=.4, masse=.5, wind=.05)); return out

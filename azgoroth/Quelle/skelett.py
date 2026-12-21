"""Skelett von Azgoroth in Ruhepose (Meter, Y oben, Blick nach +Z, Füße auf y = 0).
L = linke Körperseite (+X), R = rechte (-X). Alle Knochen haben in Ruhe keine Drehung (Weltachsen)."""
import numpy as np

BONES = []          # (name, head, parent)
IDX = {}


def bone(name, head, parent=None):
    IDX[name] = len(BONES)
    BONES.append((name, np.asarray(head, float), parent))


bone('Root', (0, 0, 0))
bone('Hips', (0, 1.95, -1.05), 'Root')
bone('Spine', (0, 2.05, -0.15), 'Hips')
bone('Chest', (0, 2.15, 0.75), 'Spine')
bone('Neck1', (0, 2.45, 1.35), 'Chest')
bone('Neck2', (0, 2.95, 1.75), 'Neck1')
bone('Neck3', (0, 3.45, 1.95), 'Neck2')
bone('Neck4', (0, 3.85, 2.05), 'Neck3')
bone('Head', (0, 4.08, 2.2), 'Neck4')
bone('Jaw', (0, 3.96, 2.33), 'Head')
bone('Throat', (0, 3.915, 2.5), 'Head')
TAIL = [(0, 1.85, -1.85), (0, 1.62, -2.65), (0, 1.35, -3.45), (0.1, 1.05, -4.25), (0.3, 0.8, -5.0),
        (0.65, 0.58, -5.7), (1.1, 0.45, -6.3), (1.65, 0.38, -6.75)]
TAIL_TIP = np.array([2.2, 0.33, -7.05])
for i, p in enumerate(TAIL):
    bone(f'Tail{i + 1}', p, 'Hips' if i == 0 else f'Tail{i}')

LEG = {}
for s, sx in (('L', 1), ('R', -1)):
    # Vorderbein: Oberarm, Unterarm, Hand, Zehen
    bone('Arm' + s, (sx * 0.62, 1.95, 0.8), 'Chest')
    bone('Fore' + s, (sx * 0.78, 1.15, 0.5), 'Arm' + s)
    bone('Hand' + s, (sx * 0.8, 0.32, 0.95), 'Fore' + s)
    bone('Fingers' + s, (sx * 0.82, 0.12, 1.2), 'Hand' + s)
    # Hinterbein (Zehengänger): Oberschenkel, Schienbein, Mittelfuß, Zehen
    bone('Thigh' + s, (sx * 0.6, 1.8, -1.0), 'Hips')
    bone('Shin' + s, (sx * 0.82, 1.1, -0.55), 'Thigh' + s)
    bone('Foot' + s, (sx * 0.86, 0.55, -1.35), 'Shin' + s)
    bone('Toes' + s, (sx * 0.86, 0.12, -0.95), 'Foot' + s)
    # Flügel: Schulter, Ellbogen, Handgelenk, vier Finger
    bone('Wing' + s, (sx * 0.42, 2.7, 0.55), 'Chest')
    bone('WingFore' + s, (sx * 1.45, 3.55, 0.15), 'Wing' + s)
    bone('WingHand' + s, (sx * 2.7, 4.55, 0.55), 'WingFore' + s)
    for k in range(4):
        bone(f'Finger{k + 1}' + s, (sx * 2.7, 4.55, 0.55), 'WingHand' + s)

# Nur Phönixform: drei Schweiffedern mit je vier Gelenken am Schwanzende. Stehen am Ende der Liste, die Lavaform lässt sie weg.
N_LAVA = len(BONES)
PLUME = {}
for a_, (dx, dy, dz) in {'L': (0.05, 0.22, -0.98), 'M': (0.42, 0.3, -0.86), 'R': (0.8, 0.2, -0.56)}.items():
    P_ = [np.array([2.1, 0.36, -7.0]) + np.array([dx, dy, dz]) * k + np.array([0, -0.045, 0]) * k * k for k in (0, 0.95, 1.95, 2.95, 3.9)]; PLUME[a_] = P_
    for j in range(4): bone(f'Plume{a_}{j + 1}', P_[j], 'Tail8' if j == 0 else f'Plume{a_}{j}')

TOE_TIP_F = 0.33   # Zehenlänge vorn (z), Zehenspitzen bei z = Fingers + 0.33
TOE_TIP_R = 0.40
FINGER_TIPS = [(5.9, 3.9, -0.3), (5.55, 2.55, -1.45), (4.55, 1.72, -2.2), (3.3, 1.45, -2.55)]
WING_BODY = [(0.42, 2.7, 0.55), (0.55, 2.45, -0.35), (0.52, 2.25, -1.3)]   # Ansatzlinie der Flughaut am Rumpf


def head(name):
    return BONES[IDX[name]][1].copy()


def mirror(p, sx):
    p = np.array(p, float); p[0] *= sx; return p

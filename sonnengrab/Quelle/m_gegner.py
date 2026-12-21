"""Gegner, Mini-Boss und Boss der unterirdischen Wüste. Format wie v2/assets/creatures (Idle, Move, Attack + Zusatzclips)."""
from common import *
from creature import *

CREATURES = []
def creature(fn):
    CREATURES.append(fn); return fn


def leg(top, bot, r1, r2, col, n=5):
    return tube([top, bot], r1, n, col, r_end=r2)


# ====================================================================== Zweibeiner-Grundgerüst
def biped(R, H=2.0, chest_y=None):
    k = H / 2.0
    R.bone('Root', (0, 0, 0))
    R.bone('Hips', (0, 1.0 * k, 0), 'Root')
    R.bone('Chest', (0, 1.3 * k, 0), 'Hips')
    R.bone('Head', (0, 1.68 * k, 0), 'Chest')
    for s, sx in (('L', 1), ('R', -1)):
        R.bone('Arm' + s, (sx * 0.34 * k, 1.56 * k, 0), 'Chest')
        R.bone('Fore' + s, (sx * 0.4 * k, 1.22 * k, 0.02 * k), 'Arm' + s)
        R.bone('Leg' + s, (sx * 0.14 * k, 0.98 * k, 0), 'Hips')
        R.bone('Shin' + s, (sx * 0.15 * k, 0.52 * k, 0.03 * k), 'Leg' + s)
    return k


def walk_pose(u, amp=24, arm=18, bob=0.03, k=1.0):
    return {'Hips.t': (0, bob * k * abs(C(u)), 0), 'Hips': (0, 5 * S(u), 0), 'Chest': (2, -6 * S(u), 0),
            'LegL': (-amp * S(u), 0, 0), 'LegR': (amp * S(u), 0, 0),
            'ShinL': (30 * max(0, S(u + 0.25)), 0, 0), 'ShinR': (30 * max(0, -S(u + 0.25)), 0, 0),
            'ArmL': (arm * S(u), 0, 6), 'ArmR': (-arm * S(u), 0, -6), 'ForeL': (-12, 0, 0), 'ForeR': (-12, 0, 0)}


def idle_pose(u, k=1.0):
    return {'Hips.t': (0, -0.01 * k * (1 + S(u)), 0), 'Chest': (2 * S(u), 3 * S(u, 1), 0), 'Head': (-2 * S(u), 8 * S(u + 0.2), 0),
            'ArmL': (2 * S(u), 0, 7 + 2 * S(u)), 'ArmR': (2 * S(u), 0, -7 - 2 * S(u)), 'ForeL': (-10, 0, 0), 'ForeR': (-10, 0, 0)}


def fall_back(u, k=1.0):
    f = ease(u / 0.7)
    return {'Root': (-82 * f, 0, 0), 'Root.t': (0, 0.05 * k * np.sin(np.pi * min(1, u / 0.7)), -0.3 * k * f), 'Head': (-20 * f, 0, 0),
            'ArmL': (-40 * f, 0, 40 * f), 'ArmR': (-40 * f, 0, -40 * f), 'LegL': (-25 * f, 0, 0), 'ShinL': (30 * f, 0, 0)}


def hit_pose(u):
    k = env(u, 0, 0.25, 0.35, 1.0)
    return {'Chest': (-14 * k, 8 * k, 0), 'Head': (-12 * k, 0, 0), 'Hips.t': (0, 0, -0.06 * k), 'ArmL': (0, 0, 20 * k), 'ArmR': (0, 0, -20 * k)}




BAND, BAND2, BAND3 = '#e3d6b4', '#c8b48a', '#a8946a'


# ====================================================================== Mumie
@creature
def mumie():
    R = Rig('MummyGuard'); k = biped(R, 1.95)
    def wrap(m, seed):
        m.vary(0.06, seed)
        m.where(lambda c, n: ((c[:, 1] * 9).astype(int) % 2) == 0, BAND2)
        return m
    hips = wrap(lathe([(0.24, 0.84 * k), (0.28, 1.0 * k), (0.25, 1.12 * k)], 7, BAND), 1) + box(0.5 * k, 0.12, 0.3 * k, P['lapis']).t(0, 0.95 * k, 0) + box(0.12, 0.3, 0.05, P['gold'], 'gold').t(0, 0.78 * k, 0.15 * k)
    R.add('Hips', hips)
    for s, sx in (('L', 1), ('R', -1)):
        R.add('Leg' + s, wrap(leg((sx * 0.14 * k, 0.98 * k, 0), (sx * 0.15 * k, 0.54 * k, 0.03 * k), 0.1, 0.085, BAND), 2))
        R.add('Shin' + s, wrap(leg((sx * 0.15 * k, 0.52 * k, 0.03 * k), (sx * 0.15 * k, 0.08, 0.02), 0.085, 0.07, BAND2), 3) + box(0.14, 0.1, 0.26, BAND3).t(sx * 0.15 * k, 0, 0.06))
    chest = wrap(lathe([(0.25, 1.1 * k), (0.3, 1.35 * k), (0.32, 1.55 * k), (0.2, 1.66 * k)], 8, BAND).s(1.1, 1, 0.8), 4)
    chest = chest + torus(0.26, 0.05, 12, 3, P['tuerkis']).s(1.1, 0.4, 0.85).t(0, 1.6 * k, 0.02) + ico(0.07, 0, P['magie'], 'magic').s(1, 1.2, 0.5).t(0, 1.42 * k, 0.22)
    strip = tube([(0.1, 1.3 * k, -0.2), (0.15, 0.9 * k, -0.28), (0.1, 0.6 * k, -0.3)], 0.03, 3, BAND2, r_end=0.01)
    R.add('Chest', chest + strip)
    head = wrap(ico(0.17, 1, BAND).s(0.95, 1.15, 1).t(0, 1.83 * k, 0.02), 5)
    head = head + box(0.24, 0.05, 0.05, P['schwarz']).t(0, 1.85 * k, 0.17) + box(0.06, 0.04, 0.03, P['magie'], 'magic').t(-0.06, 1.86 * k, 0.19) + box(0.06, 0.04, 0.03, P['magie'], 'magic').t(0.06, 1.86 * k, 0.19)
    head = head + tube([(0.1, 1.95 * k, -0.08), (0.2, 1.75 * k, -0.2), (0.22, 1.55 * k, -0.18)], 0.025, 3, BAND2, r_end=0.008)
    R.add('Head', head)
    for s, sx in (('L', 1), ('R', -1)):
        R.add('Arm' + s, wrap(leg((sx * 0.34 * k, 1.56 * k, 0), (sx * 0.4 * k, 1.22 * k, 0.02 * k), 0.08, 0.07, BAND), 6))
        fore = wrap(leg((sx * 0.4 * k, 1.22 * k, 0.02 * k), (sx * 0.42 * k, 0.94 * k, 0.04 * k), 0.07, 0.06, BAND2), 7)
        for j in range(3): fore = fore + cone(0.015, 0.1, 3, BAND3).r(180, 0, 0).t(sx * 0.42 * k + (j - 1) * 0.025, 0.9 * k, 0.04 * k)
        fore = fore + tube([(sx * 0.41 * k, 1.05 * k, 0.05), (sx * 0.5 * k, 0.95 * k, 0.0), (sx * 0.48 * k, 0.8 * k, -0.02)], 0.02, 3, BAND, r_end=0.006)
        R.add('Fore' + s, fore)

    def idle(u):
        return {'Hips.t': (0, -0.01 * (1 + S(u)), 0), 'Chest': (10 + 2 * S(u), 6 * S(u), 4 * S(u, 1)), 'Head': (5, 15 * S(u + 0.2), 8 * S(u)),
                'ArmL': (-70 + 4 * S(u), 0, 8), 'ArmR': (-70 + 4 * S(u + 0.3), 0, -8), 'ForeL': (-10, 0, 0), 'ForeR': (-10, 0, 0)}
    def move(u):  # schlurfend
        return {'Hips.t': (0, 0.02 * abs(C(u)), 0), 'Hips': (0, 8 * S(u), 6 * S(u)), 'Chest': (14, -6 * S(u), -5 * S(u)), 'Head': (5, 0, 8 * S(u)),
                'LegL': (-18 * S(u), 0, 0), 'LegR': (18 * S(u), 0, 0), 'ShinL': (10 * max(0, S(u + 0.25)), 0, 0), 'ShinR': (10 * max(0, -S(u + 0.25)), 0, 0),
                'ArmL': (-75 + 5 * S(u), 0, 6), 'ArmR': (-75 - 5 * S(u), 0, -6)}
    def attack(u):  # mit beiden Armen zuschlagen
        up = env(u, 0, 0.35, 0.4, 0.5); dn = env(u, 0.4, 0.55, 0.7, 1.0)
        return {'ArmL': (-140 * up - 50 * dn, 0, 20 * up), 'ArmR': (-140 * up - 50 * dn, 0, -20 * up), 'ForeL': (-30 * up, 0, 0), 'ForeR': (-30 * up, 0, 0),
                'Chest': (-10 * up + 30 * dn, 0, 0), 'Hips.t': (0, -0.05 * dn, 0.12 * dn), 'Head': (-15 * up + 10 * dn, 0, 0)}
    def rise(u):  # steigt aus dem Sand
        f = ease(u / 0.8)
        return {'Root.t': (0, -1.9 * (1 - f), 0), 'Chest': (30 * (1 - f), 0, 10 * np.sin(u * 20) * (1 - f)), 'ArmL': (-150 * (1 - f) - 70 * f, 0, 10), 'ArmR': (-120 * (1 - f) - 70 * f, 0, -10)}
    def death(u):
        f = ease(u / 0.6); s = ease((u - 0.3) / 0.7)
        return {'LegL': (-50 * f, 0, 0), 'ShinL': (80 * f, 0, 0), 'LegR': (-50 * f, 0, 0), 'ShinR': (80 * f, 0, 0), 'Hips.t': (0, -0.6 * f, 0.1 * f),
                'Chest': (40 * f, 0, 0), 'Head': (30 * f, 0, 20 * f), 'ArmL': (10 * f, 0, 40 * f), 'ArmR': (10 * f, 0, -40 * f), 'Root.s': max(0.05, 1 - 0.95 * s)}
    R.clip('Idle', 3.0, idle).clip('Move', 1.4, move).clip('Attack', 1.1, attack, loop=False).clip('Rise', 1.6, rise, loop=False)
    R.clip('Hit', 0.45, hit_pose, loop=False).clip('Death', 1.6, death, loop=False)
    return R


# ====================================================================== Sandkobra
@creature
def sandkobra():
    R = Rig('SandCobra')
    SC, SC2, BEL = '#b8893f', '#7a5426', '#e8d29a'
    R.bone('Root', (0, 0, 0)); R.bone('Body', (0, 0.25, 0), 'Root')
    tail = [(0, 0.2, -0.3), (0.35, 0.18, -0.7), (0.1, 0.16, -1.15), (-0.3, 0.14, -1.45), (-0.1, 0.12, -1.85)]
    for i, p in enumerate(tail): R.bone(f'Tail{i}', p, 'Body' if i == 0 else f'Tail{i-1}')
    neck = [(0, 0.3, 0.15), (0, 0.9, 0.25), (0, 1.5, 0.3)]
    for i, p in enumerate(neck): R.bone(f'Neck{i}', p, 'Body' if i == 0 else f'Neck{i-1}')
    R.bone('Head', (0, 2.0, 0.35), 'Neck2'); R.bone('Jaw', (0, 1.98, 0.45), 'Head')
    coil = torus(0.45, 0.2, 12, 6, SC).s(1, 0.8, 1).t(0, 0.18, 0).vary(0.06, 2)
    R.add('Body', coil.grad(SC2, SC, lo=0, hi=0.4))
    pts = [(0, 0.2, 0)] + tail
    for i, p in enumerate(tail):
        nxt = tail[i + 1] if i < len(tail) - 1 else (0.1, 0.1, -2.15)
        R.add(f'Tail{i}', tube([p, nxt], 0.18 - i * 0.03, 6, SC if i % 2 else SC2, r_end=0.15 - i * 0.03))
    for i, p in enumerate(neck):
        nxt = neck[i + 1] if i < len(neck) - 1 else (0, 2.0, 0.35)
        seg = tube([p, nxt], 0.17 - i * 0.02, 7, SC, r_end=0.15 - i * 0.02) + tube([np.add(p, (0, 0, 0.1)), np.add(nxt, (0, 0, 0.1))], 0.1, 5, BEL, r_end=0.09)
        if i == 2:  # Haube
            hood = extrude([(-0.45, -0.3), (0.45, -0.3), (0.38, 0.35), (0, 0.5), (-0.38, 0.35)], 0.05, SC2).t(0, 1.75, 0.22)
            hood = hood + glyph(0, 0.35, 0.03, P['gold'], 'gold').t(0, 1.8, 0.27) + extrude([(-0.3, -0.2), (0.3, -0.2), (0.25, 0.25), (-0.25, 0.25)], 0.02, BEL).t(0, 1.75, 0.25)
            seg = seg + hood
        R.add(f'Neck{i}', seg)
    head = ico(0.16, 1, SC).s(1.0, 0.7, 1.4).t(0, 2.03, 0.42) + ico(0.035, 0, P['magie'], 'magic').t(0.09, 2.09, 0.5) + ico(0.035, 0, P['magie'], 'magic').t(-0.09, 2.09, 0.5)
    head = head + torus(0.1, 0.02, 8, 3, P['gold'], 'gold').t(0, 2.12, 0.38)
    R.add('Head', head)
    jaw = box(0.18, 0.05, 0.28, BEL).t(0, 1.95, 0.52) + cone(0.015, 0.07, 3, P['weiss']).r(180, 0, 0).t(0.05, 2.0, 0.64) + cone(0.015, 0.07, 3, P['weiss']).r(180, 0, 0).t(-0.05, 2.0, 0.64)
    R.add('Jaw', jaw)
    R.mesh.vary(0.04, 3)

    def wave(u, amp, sp=1, ph=0):
        return {f'Tail{i}': (0, amp * S(u * sp + i * 0.2 + ph), 0) for i in range(5)}
    def idle(u):
        return mergepose({'Neck0': (3 * S(u), 0, 5 * S(u)), 'Neck1': (0, 0, -8 * S(u)), 'Neck2': (0, 0, 6 * S(u + 0.25)), 'Head': (-3 * S(u), 0, 0), 'Jaw': (3 * max(0, S(u, 3)), 0, 0)}, wave(u, 8))
    def move(u):
        return mergepose({'Body': (0, 10 * S(u), 0), 'Neck0': (10, 0, 6 * S(u)), 'Neck1': (8, 0, -6 * S(u))}, wave(u, 22, 1))
    def attack(u):  # zurückziehen und Gift spucken
        b = env(u, 0, 0.4, 0.45, 0.55); s = env(u, 0.45, 0.55, 0.7, 1.0)
        return {'Neck0': (-12 * b + 15 * s, 0, 0), 'Neck1': (-20 * b + 25 * s, 0, 0), 'Neck2': (-15 * b + 20 * s, 0, 0), 'Head': (10 * b - 10 * s, 0, 0), 'Jaw': (45 * env(u, 0.35, 0.5, 0.65, 0.8), 0, 0)}
    def bite(u):
        s = env(u, 0.2, 0.4, 0.5, 1.0)
        return {'Neck0': (30 * s, 0, 0), 'Neck1': (30 * s, 0, 0), 'Neck2': (20 * s, 0, 0), 'Jaw': (40 * env(u, 0.15, 0.35, 0.45, 0.6), 0, 0)}
    def death(u):
        f = ease(u / 0.7)
        return mergepose({'Neck0': (70 * f, 0, 10 * f), 'Neck1': (40 * f, 0, 0), 'Neck2': (20 * f, 0, 0), 'Head': (20 * f, 0, 0), 'Jaw': (30 * f, 0, 0)}, wave(u, 15 * (1 - f), 3))
    R.clip('Idle', 3.0, idle).clip('Move', 1.0, move).clip('Attack', 1.1, attack, loop=False).clip('Bite', 0.8, bite, loop=False)
    R.clip('Hit', 0.4, lambda u: {'Neck1': (-20 * env(u, 0, 0.2, 0.3, 1), 0, 10 * env(u, 0, 0.2, 0.3, 1))}, loop=False).clip('Death', 1.4, death, loop=False)
    return R


def scarab_rig(R, k=1.0, shell=('#1f5f55', '#2f8a6a'), gold=None, claws=False, horn=True):
    """Käferkörper: Body, Head, ShellL/R, WingL/R, 6 Beine; optional Scheren (ClawL/R mit PincerL/R)."""
    SH, SH2 = shell; GD = gold or P['gold']
    R.bone('Root', (0, 0, 0)); R.bone('Body', (0, 0.7 * k, 0), 'Root'); R.bone('Head', (0, 0.72 * k, 0.75 * k), 'Body')
    for s, sx in (('L', 1), ('R', -1)):
        R.bone('Shell' + s, (sx * 0.1 * k, 1.0 * k, 0.35 * k), 'Body'); R.bone('Wing' + s, (sx * 0.15 * k, 1.0 * k, 0.3 * k), 'Body')
        for j, z in enumerate((0.4, 0.0, -0.4)): R.bone(f'Leg{s}{j}', (sx * 0.45 * k, 0.55 * k, z * k), 'Body')
        if claws:
            R.bone('Claw' + s, (sx * 0.35 * k, 0.65 * k, 0.9 * k), 'Head'); R.bone('Pincer' + s, (sx * 0.75 * k, 0.6 * k, 1.6 * k), 'Claw' + s)
    body = ico(0.55 * k, 1, P['schwarz']).s(1.0, 0.6, 1.4).t(0, 0.7 * k, 0) + ico(0.4 * k, 1, SH).s(1.1, 0.55, 0.7).t(0, 0.78 * k, 0.55 * k)
    body = body + box(0.9 * k, 0.06 * k, 0.06 * k, GD, 'gold').t(0, 0.95 * k, 0.42 * k) + ico(0.06 * k, 0, P['magie'], 'magic').s(1, 0.5, 1).t(0, 1.04 * k, 0.55 * k)
    R.add('Body', body)
    head = ico(0.25 * k, 1, P['schwarz']).s(1.2, 0.7, 0.9).t(0, 0.7 * k, 0.95 * k)
    if horn: head = head + lathe([(0.07 * k, 0), (0.05 * k, 0.25 * k), (0, 0.5 * k)], 5, GD, 'gold').r(-40, 0, 0).t(0, 0.8 * k, 1.05 * k)
    for sx in (-1, 1):
        head = head + lathe([(0.04 * k, 0), (0.02 * k, 0.15 * k), (0, 0.25 * k)], 4, P['basalt']).r(90, 0, sx * 30).t(sx * 0.12 * k, 0.6 * k, 1.15 * k) + ico(0.05 * k, 0, P['magie'], 'magic').t(sx * 0.17 * k, 0.75 * k, 1.1 * k)
    R.add('Head', head)
    for s, sx in (('L', 1), ('R', -1)):
        sh = ico(0.5 * k, 1, SH2).s(0.55, 0.35, 1.3).t(sx * 0.26 * k, 0.98 * k, -0.15 * k).jitter(0.02 * k, 3)
        sh = sh + box(0.03 * k, 0.03 * k, 1.1 * k, GD, 'gold').t(sx * 0.02 * k, 1.15 * k, -0.15 * k) + glyph(sx + 4, 0.22 * k, 0.02 * k, GD, 'gold').r(-90, 0, 0).t(sx * 0.3 * k, 1.16 * k, -0.2 * k)
        R.add('Shell' + s, sh.grad(SH, SH2, lo=0.8 * k, hi=1.2 * k))
        R.add('Wing' + s, extrude([(0, 0), (0.25 * k, -0.2 * k), (0.2 * k, -1.1 * k), (0.05 * k, -0.9 * k)], 0.01 * k, '#c9e8e0', 'magic').s(sx, 1, 1).r(-90, 0, 0).t(sx * 0.15 * k, 1.0 * k, 0.3 * k))
        for j, z in enumerate((0.4, 0.0, -0.4)):
            zz = z * k; dz = (1 - j) * 0.15 * k
            lg = tube([(sx * 0.45 * k, 0.55 * k, zz), (sx * 0.8 * k, 0.75 * k, zz + dz), (sx * 0.95 * k, 0.02, zz + dz * 1.6)], 0.07 * k, 5, P['schwarz'], r_end=0.035 * k)
            lg = lg + cone(0.035 * k, 0.12 * k, 3, GD, 'gold').t(sx * 0.8 * k, 0.75 * k, zz + dz) + box(0.1 * k, 0.05 * k, 0.12 * k, P['basalt']).t(sx * 0.95 * k, 0, zz + dz * 1.6)
            R.add(f'Leg{s}{j}', lg)
        if claws:
            R.add('Claw' + s, tube([(sx * 0.35 * k, 0.65 * k, 0.9 * k), (sx * 0.65 * k, 0.75 * k, 1.25 * k), (sx * 0.75 * k, 0.6 * k, 1.6 * k)], 0.1 * k, 5, P['schwarz'], r_end=0.09 * k)
                  + box(0.2 * k, 0.08 * k, 0.4 * k, GD, 'gold').t(sx * 0.6 * k, 0.8 * k, 1.2 * k))
            pin = ico(0.18 * k, 1, P['schwarz']).s(0.8, 0.6, 1.3).t(sx * 0.75 * k, 0.6 * k, 1.75 * k)
            pin = pin + lathe([(0.07 * k, 0), (0.05 * k, 0.25 * k), (0, 0.45 * k)], 4, GD, 'gold').r(80, 0, sx * -18).t(sx * 0.82 * k, 0.6 * k, 1.85 * k)
            pin = pin + lathe([(0.06 * k, 0), (0.04 * k, 0.2 * k), (0, 0.38 * k)], 4, GD, 'gold').r(80, 0, sx * 28).t(sx * 0.66 * k, 0.6 * k, 1.85 * k)
            R.add('Pincer' + s, pin)


def beetle_legs(u, amp=20, sp=1):
    d = {}
    for s, sg in (('L', 1), ('R', -1)):
        for j in range(3):
            ph = j * 0.33 + (0.5 if s == 'R' else 0)
            d[f'Leg{s}{j}'] = (0, amp * S(u * sp + ph), sg * 12 * max(0, C(u * sp + ph)))
    return d


# ====================================================================== Kleiner Skarabäus (Schwarm)
@creature
def skarabaeus_klein():
    R = Rig('SwarmScarab'); scarab_rig(R, 0.32, ('#2f4f8a', '#4a74c0'), horn=False)
    R.mesh.vary(0.05, 4)
    R.clip('Idle', 1.6, lambda u: mergepose({'Body.t': (0, 0.006 * S(u, 2), 0), 'Head': (0, 15 * S(u), 0)}, beetle_legs(u, 5)))
    R.clip('Move', 0.4, lambda u: mergepose({'Body': (0, 6 * S(u), 0), 'Body.t': (0, 0.01 * abs(S(u, 2)), 0)}, beetle_legs(u, 28, 2)))
    R.clip('Attack', 0.6, lambda u: {'Body.t': (0, 0.08 * env(u, 0.1, 0.35, 0.45, 0.8), 0.12 * env(u, 0.3, 0.5, 0.55, 0.9)), 'Head': (25 * env(u, 0.3, 0.5, 0.55, 0.8), 0, 0),
                                       'ShellL': (0, 0, -20 * env(u, 0, 0.3, 0.6, 1)), 'ShellR': (0, 0, 20 * env(u, 0, 0.3, 0.6, 1))}, loop=False)
    R.clip('Death', 0.8, lambda u: mergepose({'Root': (0, 0, 180 * ease(u / 0.5)), 'Root.t': (0, 0.15 * np.sin(np.pi * min(1, u / 0.5)) + 0.42 * ease(u / 0.5), 0)}, beetle_legs(u, 35, 6)), loop=False)
    R.clip('Hit', 0.3, lambda u: {'Body': (-15 * env(u, 0, 0.3, 0.4, 1), 0, 0)}, loop=False)
    return R


# ====================================================================== Kheret, der Skarabäuskönig (Boss)
@creature
def skarabaeus_koenig():
    R = Rig('ScarabKing'); k = 2.6
    scarab_rig(R, k, ('#1c4a6e', '#2f78a8'), P['gold'], claws=True, horn=True)
    R.bone('Sun', (0, 1.9 * k, 0.95 * k), 'Head')
    R.bone('Crown', (0, 1.05 * k, 1.0 * k), 'Head')
    # Goldpanzer, Juwelen, Krone mit Sonnenscheibe zwischen zwei Hörnern
    armor = M()
    for i in range(5): armor = armor + box((0.95 - i * 0.12) * k, 0.05 * k, 0.12 * k, P['gold'], 'gold').t(0, (0.38 - i * 0.02) * k, (0.4 - i * 0.22) * k)
    armor = armor + torus(0.45 * k, 0.05 * k, 14, 3, P['lapis']).s(1.1, 0.4, 0.8).t(0, 0.85 * k, 0.6 * k) + torus(0.45 * k, 0.03 * k, 14, 3, P['gold'], 'gold').s(1.15, 0.45, 0.85).t(0, 0.88 * k, 0.6 * k)
    for j in range(5): armor = armor + crystal(0.04 * k, 0.12 * k, 6, 0.4, 0.4, P['rot'] if j % 2 else P['tuerkis'], 'magic' if j % 2 == 0 else 'warm').r(90, 0, 0).t((j - 2) * 0.15 * k, 0.82 * k, 0.95 * k)
    R.add('Body', armor)
    crown = M()
    for sx in (-1, 1): crown = crown + tube([(sx * 0.15 * k, 0.9 * k, 1.0 * k), (sx * 0.4 * k, 1.3 * k, 0.95 * k), (sx * 0.35 * k, 1.75 * k, 0.9 * k)], 0.06 * k, 5, P['gold'], 'gold', r_end=0.02 * k)
    crown = crown + lathe([(0.2 * k, 0.88 * k), (0.22 * k, 1.0 * k), (0.15 * k, 1.05 * k)], 8, P['gold'], 'gold').t(0, 0, 1.0 * k) + cone(0.05 * k, 0.2 * k, 4, P['gold'], 'gold').t(0, 1.0 * k, 1.18 * k)
    R.add('Crown', crown)
    sun = ico(0.32 * k, 1, P['sonne'], 'sun').s(1, 1, 0.5).t(0, 1.9 * k, 0.95 * k) + torus(0.34 * k, 0.04 * k, 16, 3, P['gold'], 'gold').r(90, 0, 0).t(0, 1.9 * k, 0.95 * k)
    for j in range(12): sun = sun + cone(0.03 * k, 0.14 * k, 3, P['gold3'], 'gold').r(0, 0, -90).t(0.4 * k, 0, 0).r(0, 0, j * 30).r(0, 0, 0).t(0, 1.9 * k, 0.95 * k)
    R.add('Sun', sun)
    R.mesh.vary(0.04, 6)
    ATT = {}
    def base(u):
        return {'Sun': (0, 0, 360 * u), 'Sun.s': 1 + 0.06 * max(0, S(u, 3)) ** 4}
    def idle(u):
        return mergepose(base(u), {'Body.t': (0, 0.03 * S(u, 2), 0), 'Head': (4 * S(u), 8 * S(u), 0), 'ClawL': (5 * S(u), 0, 0), 'ClawR': (5 * S(u + 0.5), 0, 0),
                                   'PincerL': (0, 10 * max(0, S(u, 2)), 0), 'PincerR': (0, -10 * max(0, S(u + 0.25, 2)), 0)}, beetle_legs(u, 4))
    def move(u):
        return mergepose(base(u), {'Body': (0, 4 * S(u), 2 * S(u, 2)), 'Body.t': (0, 0.06 * abs(S(u, 2)), 0), 'ClawL': (-8, 0, 0), 'ClawR': (-8, 0, 0)}, beetle_legs(u, 22, 2))
    def attack(u):  # 0 Scherenhieb: beide Scheren schnappen nach vorn
        w = env(u, 0, 0.35, 0.4, 0.5); h = env(u, 0.4, 0.55, 0.65, 1.0)
        return mergepose(base(u), {'ClawL': (-30 * w + 25 * h, -30 * w + 40 * h, 0), 'ClawR': (-30 * w + 25 * h, 30 * w - 40 * h, 0), 'PincerL': (0, -35 * w + 30 * h, 0), 'PincerR': (0, 35 * w - 30 * h, 0),
                                   'Body': (-8 * w + 6 * h, 0, 0), 'Body.t': (0, 0.1 * w, -0.2 * w + 0.6 * h), 'Head': (-10 * w + 12 * h, 0, 0)})
    def burrow(u):  # 1 Eingraben und Hervorbrechen
        dn = ease(u / 0.35); up = ease((u - 0.6) / 0.25)
        y = -2.6 * dn * (1 - up)
        return mergepose(base(u), {'Root.t': (0, y, 0), 'Body': (25 * dn * (1 - up) - 30 * up * (1 - ease((u - 0.85) / 0.15)), 0, 0)}, beetle_legs(u, 30 * (1 - up), 6))
    def volley(u):  # 2 Giftsalve: aufrichten, Maul nach vorn
        r = env(u, 0, 0.35, 0.6, 0.8); s = env(u, 0.4, 0.5, 0.55, 0.7)
        return mergepose(base(u), {'Body': (-25 * r, 0, 0), 'Body.t': (0, 0.4 * r, -0.2 * r), 'Head': (-15 * r + 20 * s, 0, 0), 'ClawL': (-50 * r, 0, 20 * r), 'ClawR': (-50 * r, 0, -20 * r),
                                   'LegL0': (-30 * r, 0, 0), 'LegR0': (-30 * r, 0, 0)})
    def whirl(u):  # 3 Sandwirbel: dreht sich auf der Stelle
        return mergepose(base(u), {'Root': (0, 720 * ease(u), 0), 'Body.t': (0, 0.2 * np.sin(np.pi * u), 0), 'ClawL': (-20, 0, 40 * np.sin(np.pi * u)), 'ClawR': (-20, 0, -40 * np.sin(np.pi * u))}, beetle_legs(u, 30, 8))
    def swarm(u):  # 4 Skarabäenschwarm: Flügeldecken auf, Flügel schwirren, Brüllen
        o = env(u, 0, 0.2, 0.8, 1.0)
        return mergepose(base(u), {'ShellL': (0, 0, -60 * o), 'ShellR': (0, 0, 60 * o), 'WingL': (0, 25 * S(u, 18) * o, -35 * o), 'WingR': (0, -25 * S(u, 18) * o, 35 * o),
                                   'Head': (-20 * o, 0, 0), 'Body.t': (0, 0.2 * o, 0), 'Sun.s': 1 + 0.3 * o})
    def roar(u):  # Phasenwechsel
        o = env(u, 0, 0.2, 0.8, 1.0)
        return mergepose(base(u), {'Body': (-20 * o, 0, 0), 'Body.t': (0, 0.3 * o, 0), 'Head': (-25 * o + 4 * S(u, 10) * o, 0, 0), 'ClawL': (-60 * o, 0, 40 * o), 'ClawR': (-60 * o, 0, -40 * o), 'Sun.s': 1 + 0.5 * o})
    def hit(u):
        e = env(u, 0, 0.2, 0.3, 1)
        return mergepose(base(u), {'Body': (-10 * e, 0, 8 * e), 'Head': (-12 * e, 0, 0)})
    def death(u):
        f = ease(u / 0.6); s2 = ease((u - 0.5) / 0.5)
        return mergepose({'Root': (0, 0, 175 * f), 'Root.t': (0, 1.2 * np.sin(np.pi * min(1, u / 0.6)) + 3.5 * f, 0), 'Sun.s': max(0.05, 1 - s2), 'ShellL': (0, 0, -30 * f), 'ShellR': (0, 0, 30 * f)}, beetle_legs(u, 30 * (1 - s2), 5))
    R.clip('Idle', 3.2, idle).clip('Move', 1.2, move).clip('Attack', 1.3, attack, loop=False).clip('Burrow', 3.0, burrow, loop=False)
    R.clip('Volley', 1.5, volley, loop=False).clip('Whirl', 1.8, whirl, loop=False).clip('Swarm', 2.0, swarm, loop=False)
    R.clip('Roar', 2.2, roar, loop=False).clip('Hit', 0.5, hit, loop=False).clip('Death', 2.6, death, loop=False)
    return R


# ====================================================================== Sandskorpion
@creature
def sandskorpion():
    R = Rig('SandScorpion')
    C1, C2, C3 = '#8a5a2a', '#c08a48', '#e6c288'
    R.bone('Root', (0, 0, 0)); R.bone('Body', (0, 0.5, 0), 'Root')
    tails = [(0, 0.6, -0.55), (0, 0.85, -0.85), (0, 1.2, -0.95), (0, 1.5, -0.8), (0, 1.62, -0.5)]
    for i, p in enumerate(tails): R.bone(f'Tail{i}', p, 'Body' if i == 0 else f'Tail{i-1}')
    R.bone('Sting', (0, 1.6, -0.3), 'Tail4')
    for s, sx in (('L', 1), ('R', -1)):
        R.bone('Claw' + s, (sx * 0.3, 0.5, 0.5), 'Body'); R.bone('Pincer' + s, (sx * 0.5, 0.45, 1.05), 'Claw' + s)
        for j, z in enumerate((0.25, -0.05, -0.35)): R.bone(f'Leg{s}{j}', (sx * 0.32, 0.5, z), 'Body')
    body = ico(0.42, 1, C2).s(0.95, 0.5, 1.45).t(0, 0.52, 0).jitter(0.02, 2)
    for i, z in enumerate((0.35, 0.05, -0.25)):
        body = body + ico(0.36, 0, C1).s(1.05, 0.35, 0.45).t(0, 0.66, z) + box(0.5, 0.03, 0.05, P['gold'], 'gold').t(0, 0.78, z)
    head = box(0.42, 0.18, 0.25, C1).t(0, 0.45, 0.62)
    for sx in (-1, 1):
        head = head + ico(0.04, 0, P['magie'], 'magic').t(sx * 0.09, 0.62, 0.72) + ico(0.03, 0, P['magie'], 'magic').t(sx * 0.16, 0.6, 0.67)
        head = head + cone(0.035, 0.15, 3, C3).r(80, 0, sx * 10).t(sx * 0.06, 0.48, 0.75)
    R.add('Body', body.grad(C1, C2, lo=0.3, hi=0.8), head)
    for i, p in enumerate(tails):
        nxt = tails[i + 1] if i < len(tails) - 1 else (0, 1.6, -0.3)
        R.add(f'Tail{i}', tube([p, nxt], 0.17 - i * 0.02, 6, C2 if i % 2 else C1, r_end=0.14 - i * 0.02) + lathe([(0.17 - i * 0.02 + 0.01, 0), (0.17 - i * 0.02 + 0.01, 0.04)], 6, P['gold'], 'gold', cap0=False, cap1=False).t(*p) if i % 2 == 0 else tube([p, nxt], 0.17 - i * 0.02, 6, C2, r_end=0.14 - i * 0.02))
    R.add('Sting', ico(0.16, 1, C3).s(1, 1, 1.2).t(0, 1.6, -0.3) + lathe([(0.07, 0), (0.04, 0.2), (0, 0.42)], 5, '#9be05a', 'magic').r(115, 0, 0).t(0, 1.62, -0.2))
    for s, sx in (('L', 1), ('R', -1)):
        R.add('Claw' + s, tube([(sx * 0.3, 0.5, 0.5), (sx * 0.48, 0.55, 0.78), (sx * 0.5, 0.45, 1.05)], 0.09, 5, C1, r_end=0.08))
        pin = ico(0.18, 1, C2).s(0.8, 0.6, 1.2).t(sx * 0.5, 0.45, 1.2)
        pin = pin + lathe([(0.06, 0), (0.04, 0.2), (0, 0.32)], 4, C3).r(80, 0, sx * -15).t(sx * 0.56, 0.45, 1.3) + lathe([(0.05, 0), (0.03, 0.15), (0, 0.26)], 4, C3).r(80, 0, sx * 25).t(sx * 0.42, 0.45, 1.3)
        R.add('Pincer' + s, pin)
        for j, z in enumerate((0.25, -0.05, -0.35)):
            R.add(f'Leg{s}{j}', tube([(sx * 0.32, 0.5, z), (sx * 0.66, 0.7, z + 0.08 * (1 - j)), (sx * 1.0, 0.02, z + 0.2 * (1 - j))], 0.065, 4, C1, r_end=0.03))
    R.mesh.vary(0.05, 4)
    def legs(u, amp=18, sp=1):
        d = {}
        for s, sg in (('L', 1), ('R', -1)):
            for j in range(3):
                ph = j * 0.33 + (0.5 if s == 'R' else 0); d[f'Leg{s}{j}'] = (0, amp * S(u * sp + ph), sg * 12 * max(0, C(u * sp + ph)))
        return d
    R.clip('Idle', 2.4, lambda u: {'Body.t': (0, 0.015 * S(u, 2), 0), 'Tail0': (4 * S(u), 0, 0), 'Tail3': (6 * S(u + 0.2), 0, 0), 'Sting': (10 * S(u + 0.3), 0, 0), 'ClawL': (0, 6 * S(u), 0), 'ClawR': (0, -6 * S(u + 0.3), 0), 'PincerL': (0, 8 * max(0, S(u, 2)), 0), 'PincerR': (0, -8 * max(0, S(u + 0.25, 2)), 0)})
    R.clip('Move', 0.7, lambda u: mergepose({'Body.t': (0, 0.02 * abs(S(u, 2)), 0), 'Body': (0, 4 * S(u), 0)}, legs(u, 22, 2)))
    def attack(u):
        w = env(u, 0, 0.35, 0.4, 0.5); h = env(u, 0.4, 0.52, 0.6, 1.0)
        return {'Tail0': (-10 * w + 25 * h, 0, 0), 'Tail1': (-15 * w + 20 * h, 0, 0), 'Tail2': (-10 * w + 25 * h, 0, 0), 'Tail3': (-5 * w + 30 * h, 0, 0), 'Sting': (-20 * w + 40 * h, 0, 0), 'Body': (-6 * w + 8 * h, 0, 0), 'Body.t': (0, 0.04 * w, -0.05 * w + 0.12 * h)}
    def pinch(u):
        o = env(u, 0, 0.3, 0.35, 0.5); c = env(u, 0.35, 0.5, 0.6, 1.0)
        return {'ClawL': (-20 * o + 10 * c, -25 * o + 20 * c, 0), 'ClawR': (-20 * o + 10 * c, 25 * o - 20 * c, 0), 'PincerL': (0, -30 * o + 25 * c, 0), 'PincerR': (0, 30 * o - 25 * c, 0), 'Body.t': (0, 0, 0.15 * c)}
    def burrow(u):  # taucht aus dem Sand auf
        f = ease(u / 0.7)
        return mergepose({'Root.t': (0, -0.9 * (1 - f), 0), 'Body': (20 * (1 - f), 0, 6 * np.sin(u * 30) * (1 - f))}, legs(u, 30 * (1 - f), 8))
    R.clip('Attack', 1.0, attack, loop=False).clip('Pinch', 0.8, pinch, loop=False).clip('Emerge', 1.2, burrow, loop=False)
    R.clip('Hit', 0.4, lambda u: {'Body': (-12 * env(u, 0, 0.2, 0.3, 1), 0, 10 * env(u, 0, 0.2, 0.3, 1))}, loop=False)
    R.clip('Death', 1.3, lambda u: mergepose({'Root': (0, 0, 175 * ease((u - 0.1) / 0.6)), 'Root.t': (0, 0.45 * np.sin(np.pi * min(1, u / 0.7)) + 0.55 * ease(u / 0.6), 0), 'Tail0': (30 * ease(u / 0.6), 0, 0)}, legs(u, 30 * (1 - ease(u / 0.6)), 6)), loop=False)
    return R


def quadruped(R, k, cols, ears=0.28, snout=0.36, tail_bush=False, spikes=None, collar=None, eye=None):
    """Vierbeiner wie der Frostwolf, skaliert mit k (k = 1: Schulterhöhe 0,8 m)."""
    FUR, FUR2, FUR3, BELLY = cols
    R.bone('Root', (0, 0, 0)); R.bone('Body', (0, 0.78 * k, 0), 'Root'); R.bone('Head', (0, 1.0 * k, 0.62 * k), 'Body'); R.bone('Jaw', (0, 0.93 * k, 0.82 * k), 'Head')
    R.bone('Tail0', (0, 0.92 * k, -0.62 * k), 'Body'); R.bone('Tail1', (0, 0.86 * k, -1.0 * k), 'Tail0')
    legs = {'LegFL': (0.18, 0.8, 0.42), 'LegFR': (-0.18, 0.8, 0.42), 'LegBL': (0.18, 0.82, -0.45), 'LegBR': (-0.18, 0.82, -0.45)}
    for nm, h in legs.items(): R.bone(nm, np.array(h) * k, 'Body')
    body = ico(0.4 * k, 1, FUR2).s(0.72, 0.68, 1.45).t(0, 0.8 * k, -0.05 * k) + ico(0.36 * k, 1, FUR2).s(0.85, 0.9, 0.9).t(0, 0.86 * k, 0.32 * k)
    body.jitter(0.02 * k, 3).grad(BELLY, FUR, lo=0.6 * k, hi=1.12 * k).vary(0.06, 2)
    body.where(lambda c, n: n[:, 1] < -0.4, BELLY)
    if collar: body = body + torus(0.25 * k, 0.05 * k, 12, 3, collar[0], collar[1]).r(65, 0, 0).t(0, 0.95 * k, 0.45 * k)
    if spikes is not None: body = body + spikes
    R.add('Body', body)
    head = ico(0.24 * k, 1, FUR2).s(0.9, 0.85, 1.0).t(0, 1.03 * k, 0.66 * k).grad(FUR3, FUR, lo=0.85 * k, hi=1.25 * k)
    head = head + lathe([(0.11 * k, 0), (0.09 * k, snout * 0.55 * k), (0.05 * k, snout * k)], 6, FUR3).r(90, 0, 0).s(1, 0.85, 1).t(0, 0.98 * k, 0.78 * k)
    head = head + box(0.07 * k, 0.06 * k, 0.05 * k, P['schwarz']).t(0, 0.99 * k, (0.78 + snout) * k)
    for sx in (-1, 1):
        head = head + cone(0.08 * k, ears * k, 4, FUR).r(-8, 0, sx * -10).t(sx * 0.12 * k, 1.16 * k, 0.6 * k) + cone(0.05 * k, ears * 0.7 * k, 4, '#e8b8a0').r(-8, 0, sx * -10).t(sx * 0.12 * k, 1.17 * k, 0.62 * k)
        head = head + (box(0.07 * k, 0.035 * k, 0.03 * k, P['magie'], 'magic') if eye is None else ico(0.035 * k, 0, eye)).r(0, sx * 25, sx * -12).t(sx * 0.1 * k, 1.07 * k, 0.86 * k)
    R.add('Head', head)
    jaw = box(0.14 * k, 0.05 * k, snout * 0.8 * k, BELLY).t(0, 0.88 * k, (0.8 + snout * 0.4) * k)
    for sx in (-1, 1): jaw = jaw + cone(0.018 * k, 0.06 * k, 3, '#ffffff').t(sx * 0.05 * k, 0.93 * k, (0.8 + snout * 0.75) * k)
    R.add('Jaw', jaw)
    if tail_bush:
        R.add('Tail0', lathe([(0.08 * k, 0), (0.14 * k, 0.2 * k), (0.15 * k, 0.42 * k)], 6, FUR).r(-115, 0, 0).t(0, 0.92 * k, -0.6 * k))
        R.add('Tail1', lathe([(0.15 * k, 0), (0.12 * k, 0.2 * k), (0, 0.45 * k)], 6, FUR3).r(-130, 0, 0).t(0, 0.86 * k, -0.98 * k))
    else:
        R.add('Tail0', lathe([(0.06 * k, 0), (0.05 * k, 0.42 * k)], 5, FUR).r(-120, 0, 0).t(0, 0.92 * k, -0.6 * k))
        R.add('Tail1', lathe([(0.05 * k, 0), (0.06 * k, 0.2 * k), (0, 0.4 * k)], 5, P['schwarz']).r(-140, 0, 0).t(0, 0.86 * k, -0.98 * k))
    for nm, (x, y, z) in legs.items():
        x, y, z = x * k, y * k, z * k
        lg = tube([(x, y, z), (x, 0.42 * k, z + 0.03 * k), (x, 0.06 * k, z + 0.05 * k)], 0.09 * k, 5, FUR, r_end=0.05 * k) + box(0.1 * k, 0.07 * k, 0.15 * k, FUR3).t(x, 0, z + 0.08 * k)
        R.add(nm, lg)


def quad_clips(R, k=1.0, howl=True):
    def idle(u):
        return {'Body': (2 * S(u), 0, 0), 'Body.t': (0, 0.012 * k * S(u, 2), 0), 'Head': (4 * S(u) - 3, 14 * S(u), 0), 'Jaw': (4 + 4 * max(0, S(u, 2)), 0, 0), 'Tail0': (8 * S(u, 2), 14 * S(u, 2), 0), 'Tail1': (0, 18 * S(u + 0.1, 2), 0)}
    def move(u):
        d = {'Body.t': (0, 0.06 * k * abs(S(u)), 0), 'Body': (4 * S(u, 2), 0, 0), 'Head': (-5 * S(u, 2), 0, 0), 'Tail0': (-12, 12 * S(u), 0), 'Tail1': (0, 15 * S(u + 0.15), 0)}
        for nm, ph in [('LegFL', 0), ('LegFR', 0.08), ('LegBL', 0.5), ('LegBR', 0.58)]: d[nm] = (40 * S(u + ph), 0, 0)
        return d
    def walk(u):
        d = {'Body.t': (0, 0.015 * k * abs(S(u)), 0), 'Head': (-4 * S(u, 2), 0, 0), 'Tail0': (-5, 10 * S(u), 0)}
        for nm, ph in [('LegFL', 0), ('LegBR', 0.1), ('LegFR', 0.5), ('LegBL', 0.6)]: d[nm] = (28 * S(u + ph), 0, 0)
        return d
    def attack(u):
        crouch = env(u, 0.0, 0.3, 0.35, 0.5); lunge = env(u, 0.32, 0.5, 0.6, 1.0); bite = env(u, 0.35, 0.5, 0.55, 0.65)
        return {'Body.t': (0, -0.1 * k * crouch + 0.08 * k * lunge, 0.45 * k * lunge), 'Body': (8 * crouch - 10 * lunge, 0, 0), 'Head': (10 * crouch - 18 * lunge + 15 * bite, 0, 0),
                'Jaw': (40 * env(u, 0.25, 0.45, 0.52, 0.6), 0, 0), 'LegFL': (-25 * lunge + 15 * crouch, 0, 0), 'LegFR': (-25 * lunge + 15 * crouch, 0, 0), 'LegBL': (35 * lunge - 10 * crouch, 0, 0), 'LegBR': (35 * lunge - 10 * crouch, 0, 0)}
    def howl_(u):
        o = env(u, 0.0, 0.25, 0.8, 1.0)
        return {'Body': (-14 * o, 0, 0), 'Body.t': (0, -0.05 * k * o, -0.08 * k * o), 'Head': (-55 * o + 4 * S(u, 6) * o, 0, 0), 'Jaw': (30 * o, 0, 0), 'LegBL': (-25 * o, 0, 0), 'LegBR': (-25 * o, 0, 0)}
    def eat(u):
        o = env(u, 0, 0.2, 0.8, 1)
        return {'Head': (55 * o + 6 * S(u, 6) * o, 0, 0), 'Body': (10 * o, 0, 0), 'LegFL': (-10 * o, 0, 0), 'LegFR': (-10 * o, 0, 0), 'Tail0': (0, 15 * S(u, 2), 0)}
    def hit(u):
        e = env(u, 0, 0.2, 0.3, 1.0)
        return {'Body': (-10 * e, 0, 6 * e), 'Body.t': (0, 0, -0.12 * k * e), 'Head': (-15 * e, 10 * e, 0)}
    def death(u):
        f = ease(u / 0.6); s2 = ease((u - 0.1) / 0.5)
        return {'Root': (0, 0, 88 * s2), 'Root.t': (0.35 * k * s2, 0.1 * k * np.sin(np.pi * min(1, u / 0.6)), 0), 'Head': (25 * f, 0, 0), 'Jaw': (25 * f, 0, 0), 'LegFL': (-20 * f, 0, 10 * f), 'LegBL': (20 * f, 0, 10 * f)}
    R.clip('Idle', 2.8, idle).clip('Move', 0.62, move).clip('Walk', 1.0, walk).clip('Gallop', 0.5, move)
    R.clip('Attack', 0.9, attack, loop=False)
    if howl: R.clip('Howl', 2.0, howl_, loop=False)
    R.clip('Eating', 3.0, eat).clip('Hit', 0.4, hit, loop=False).clip('Death', 1.4, death, loop=False)


# ====================================================================== Schakal
@creature
def schakal():
    R = Rig('DesertJackal')
    spikes = M()
    for i, z in enumerate(np.linspace(0.4, -0.5, 6)): spikes = spikes + box(0.06, 0.04, 0.12, P['gold'] if i % 2 else P['lapis'], 'gold' if i % 2 else 'solid').t(0, 1.06 - abs(z) * 0.12, z)
    quadruped(R, 1.0, ('#2b241f', '#4a3a2c', '#8a6a44', '#c9a26a'), ears=0.36, snout=0.42, spikes=spikes, collar=(P['gold'], 'gold'))
    R.mesh.vary(0.05, 3)
    quad_clips(R, 1.0)
    return R


# ====================================================================== Fennek (Tier)
@creature
def fennek():
    R = Rig('Fennec'); k = 0.42
    quadruped(R, k, ('#d9b27a', '#e8c892', '#f4e2bc', '#f8eed8'), ears=0.62, snout=0.32, tail_bush=True, eye=P['schwarz'])
    R.mesh.vary(0.03, 3)
    quad_clips(R, k, howl=False)
    return R


# ====================================================================== Grabgeist (schwebt, Fluchgeschoss)
@creature
def grabgeist():
    R = Rig('TombWraith')
    R.bone('Root', (0, 0, 0)); R.bone('Body', (0, 1.0, 0), 'Root'); R.bone('Head', (0, 1.55, 0.05), 'Body')
    R.bone('Tail0', (0, 0.75, -0.05), 'Body'); R.bone('Tail1', (0, 0.35, -0.15), 'Tail0')
    for s, sx in (('L', 1), ('R', -1)):
        R.bone('Arm' + s, (sx * 0.3, 1.38, 0.05), 'Body'); R.bone('Hand' + s, (sx * 0.55, 0.95, 0.25), 'Arm' + s)
    W1, W2, W3 = '#3a2f4a', '#5a4a6e', '#1f1a2a'
    robe = lathe([(0.3, 0.75), (0.36, 1.05), (0.3, 1.35), (0.16, 1.5)], 8, W2).jitter(0.03, 2).grad(W3, W2, lo=0.75, hi=1.5)
    robe = robe + torus(0.3, 0.05, 12, 3, P['gold'], 'gold').s(1, 0.4, 0.9).t(0, 1.38, 0) + ico(0.06, 0, P['magie'], 'magic').t(0, 1.25, 0.32)
    for k in range(5): robe = robe + box(0.05, 0.4, 0.02, P['leinen2']).t(-0.2 + k * 0.1, 0.85, 0.33).r(0, 0, (k - 2) * 6)
    R.add('Body', robe)
    tail0 = lathe([(0.12, 0.35), (0.26, 0.55), (0.31, 0.76)], 8, W1).jitter(0.03, 3)
    for k in range(8): tail0 = tail0 + extrude([(0, 0), (0.1, -0.28), (-0.06, -0.14)], 0.02, W2).r(0, k * 45, 0).t(np.sin(k * 0.785) * 0.26, 0.48, np.cos(k * 0.785) * 0.26)
    R.add('Tail0', tail0.grad(W3, W1, lo=0.3, hi=0.76))
    R.add('Tail1', lathe([(0, -0.1), (0.08, 0.05), (0.13, 0.35)], 6, W3).jitter(0.02, 4))
    hood = lathe([(0.0, 1.42), (0.22, 1.45), (0.25, 1.62), (0.18, 1.8), (0.05, 1.95), (0, 2.02)], 7, W1).r(-12, 0, 0, about=np.array([0, 1.5, 0])).jitter(0.02, 5)
    mask = lathe([(0.0, 0), (0.12, 0.03), (0.13, 0.18), (0.09, 0.26), (0, 0.28)], 7, P['gold3'], 'gold').s(1, 1, 0.5).t(0, 1.47, 0.16)
    mask = mask + box(0.04, 0.1, 0.04, P['lapis']).t(0, 1.46, 0.23)
    for sx in (-1, 1): mask = mask + box(0.06, 0.025, 0.02, P['magie'], 'magic').t(sx * 0.05, 1.63, 0.22)
    R.add('Head', hood + mask)
    for s, sx in (('L', 1), ('R', -1)):
        R.add('Arm' + s, tube([(sx * 0.3, 1.38, 0.05), (sx * 0.48, 1.15, 0.12), (sx * 0.55, 0.95, 0.25)], 0.09, 6, W2, r_end=0.06) + torus(0.08, 0.02, 8, 3, P['gold'], 'gold').r(0, 0, 90).t(sx * 0.53, 1.0, 0.22))
        hand = M()
        for j in range(3): hand = hand + lathe([(0.025, 0), (0.018, -0.12), (0, -0.26)], 4, P['leinen2']).r(-35, 0, sx * (j - 1) * 18).t(sx * 0.55, 0.95, 0.25)
        R.add('Hand' + s, hand)
    R.mesh.vary(0.04, 3)
    R.lift(0.3)
    def idle(u):
        return {'Body.t': (0, 0.07 * S(u), 0), 'Body': (3 * S(u), 0, 3 * C(u)), 'Tail0': (10 * S(u + 0.15), 0, 8 * C(u + 0.1)), 'Tail1': (16 * S(u + 0.3), 0, 12 * C(u + 0.25)),
                'ArmL': (-10 + 6 * S(u + 0.2), 0, 10), 'ArmR': (-10 + 6 * S(u + 0.4), 0, -10), 'Head': (0, 10 * S(u), 0)}
    def move(u):
        return {'Body.t': (0, 0.05 * S(u, 2), 0), 'Body': (22, 0, 4 * S(u)), 'Tail0': (25 + 8 * S(u, 2), 0, 0), 'Tail1': (30 + 12 * S(u + 0.2, 2), 0, 0), 'ArmL': (40, 0, 20), 'ArmR': (40, 0, -20), 'Head': (-18, 0, 0)}
    def attack(u):  # Fluch werfen: Hände nach vorn, Stoß
        c = env(u, 0.0, 0.4, 0.5, 0.6); p = env(u, 0.45, 0.55, 0.7, 1.0)
        return {'Body': (-10 * c + 15 * p, 0, 0), 'Head': (-20 * c + 20 * p, 0, 0), 'ArmL': (-60 * c - 30 * p, -20 * c, 20), 'ArmR': (-60 * c - 30 * p, 20 * c, -20), 'HandL': (-20 * c, 0, 0), 'HandR': (-20 * c, 0, 0), 'Body.t': (0, 0.1 * c, -0.1 * c + 0.2 * p)}
    def claw(u):
        a1 = env(u, 0.05, 0.3, 0.35, 0.55); a2 = env(u, 0.35, 0.6, 0.65, 0.95)
        return {'Body': (12 * (a1 + a2), 20 * a1 - 20 * a2, 0), 'Body.t': (0, 0, 0.25 * (a1 + a2)), 'ArmL': (-80 * a1, 0, 30 - 40 * a1), 'ArmR': (-80 * a2, 0, -30 + 40 * a2)}
    def death(u):
        f = ease(u)
        return {'Body.t': (0, -0.6 * f, 0), 'Body.s': 1 - 0.9 * ease((u - 0.4) / 0.6), 'Body': (40 * f, 0, 20 * f), 'Head': (30 * f, 0, 0), 'ArmL': (30 * f, 0, 60 * f), 'ArmR': (30 * f, 0, -60 * f)}
    R.clip('Idle', 3.2, idle).clip('Move', 1.2, move).clip('Attack', 1.2, attack, loop=False).clip('Claw', 1.0, claw, loop=False)
    R.clip('Hit', 0.4, lambda u: {'Body': (-20 * env(u, 0, 0.2, 0.3, 1), 0, 0), 'Body.t': (0, 0, -0.2 * env(u, 0, 0.2, 0.3, 1))}, loop=False).clip('Death', 1.4, death, loop=False)
    return R


# ====================================================================== Grabwächter (Anubis-Krieger)
@creature
def grabwaechter():
    R = Rig('TombGuardian'); k = biped(R, 2.3)
    B, B2, W = P['schwarz'], '#3a302a', P['weiss']
    hips = lathe([(0.3, 0.84 * k), (0.34, 1.0 * k), (0.3, 1.12 * k)], 8, B) + lathe([(0.38, 0.62 * k), (0.33, 0.98 * k)], 8, W, cap0=False)
    hips = hips + box(0.62 * k, 0.09, 0.42 * k, P['gold'], 'gold').t(0, 1.04 * k, 0) + box(0.18, 0.5, 0.04, P['lapis']).t(0, 0.62 * k, 0.37)
    for j in range(4): hips = hips + box(0.18, 0.04, 0.045, P['gold'], 'gold').t(0, 0.66 * k + j * 0.12, 0.375)
    R.add('Hips', hips)
    for s, sx in (('L', 1), ('R', -1)):
        R.add('Leg' + s, leg((sx * 0.14 * k, 0.98 * k, 0), (sx * 0.15 * k, 0.54 * k, 0.03 * k), 0.12, 0.1, B))
        R.add('Shin' + s, leg((sx * 0.15 * k, 0.52 * k, 0.03 * k), (sx * 0.15 * k, 0.1, 0.02), 0.1, 0.08, B) + lathe([(0.12, 0), (0.12, 0.25)], 7, P['gold'], 'gold').t(sx * 0.15 * k, 0.3, 0.02) + box(0.18, 0.1, 0.32, B2).t(sx * 0.15 * k, 0, 0.08))
    chest = box(0.6 * k, 0.6 * k, 0.36 * k, B).t(0, 1.14 * k, 0).taper(1.25, 1.14 * k, 1.74 * k)
    chest = chest + torus(0.26 * k, 0.07 * k, 14, 3, P['lapis']).s(1.1, 0.35, 0.8).t(0, 1.62 * k, 0.02) + torus(0.26 * k, 0.04 * k, 14, 3, P['gold'], 'gold').s(1.15, 0.4, 0.85).t(0, 1.6 * k, 0.03)
    chest = chest + ico(0.07, 0, P['magie'], 'magic').s(1, 1.2, 0.5).t(0, 1.45 * k, 0.2 * k)
    R.add('Chest', chest)
    head = ico(0.15 * k, 1, B).s(1, 1, 1.15).t(0, 1.82 * k, 0) + lathe([(0.07 * k, 0), (0.05 * k, 0.18 * k), (0.02 * k, 0.28 * k)], 5, B).r(82, 0, 0).t(0, 1.78 * k, 0.1 * k)
    for sx in (-1, 1):
        head = head + cone(0.045 * k, 0.26 * k, 4, B).r(-8, 0, sx * -8).t(sx * 0.07 * k, 1.92 * k, -0.02 * k) + box(0.05 * k, 0.022 * k, 0.02 * k, P['magie'], 'magic').t(sx * 0.06 * k, 1.86 * k, 0.13 * k)
    head = head + extrude([(-0.17 * k, 1.62 * k), (0.17 * k, 1.62 * k), (0.13 * k, 1.9 * k), (-0.13 * k, 1.9 * k)], 0.18 * k, P['lapis']).t(0, 0, -0.08 * k)
    for j in range(3): head = head + box(0.34 * k, 0.02 * k, 0.19 * k, P['gold'], 'gold').t(0, (1.66 + j * 0.08) * k, -0.08 * k)
    R.add('Head', head)
    for s, sx in (('L', 1), ('R', -1)):
        R.add('Arm' + s, leg((sx * 0.34 * k, 1.56 * k, 0), (sx * 0.4 * k, 1.22 * k, 0.02 * k), 0.09, 0.08, B) + ico(0.14 * k, 0, P['gold'], 'gold').s(1.1, 0.6, 1.1).t(sx * 0.37 * k, 1.6 * k, 0))
        fore = leg((sx * 0.4 * k, 1.22 * k, 0.02 * k), (sx * 0.42 * k, 0.94 * k, 0.04 * k), 0.085, 0.075, B) + lathe([(0.1, 0), (0.1, 0.2)], 7, P['gold'], 'gold').t(sx * 0.41 * k, 1.0 * k, 0.03 * k)
        if s == 'R':  # Chepesch (Sichelschwert)
            hx, hy, hz = -0.42 * k, 0.9 * k, 0.05 * k
            kh = cyl(0.03, 0.3, 5, col=P['holz2']).r(90, 0, 0).t(hx, hy, hz - 0.12)
            blade = [(0.12, 0.035), (0.5, 0.05), (0.68, 0.12), (0.84, 0.28), (0.92, 0.46), (0.86, 0.62), (0.74, 0.66), (0.78, 0.5), (0.74, 0.34), (0.6, 0.2), (0.45, -0.035), (0.12, -0.035)]
            bl = extrude(blade, 0.03, P['gold2'], 'gold')
            bl = bl.r(0, -90, 0)
            edge = extrude([(0.6, 0.2), (0.74, 0.34), (0.78, 0.5), (0.74, 0.66), (0.7, 0.62), (0.73, 0.5), (0.7, 0.37), (0.57, 0.24)], 0.034, P['magie'], 'magic')
            edge = edge.r(0, -90, 0)
            kh = kh + (bl + edge).t(hx, hy, hz) + ico(0.045, 0, P['gold'], 'gold').t(hx, hy, hz + 0.12)
            kh.V = (kh.V - [hx, hy, hz]) * 1.05 + [hx, hy, hz]
            fore = fore + kh.r(40, 0, 0, about=np.array([hx, hy, hz]))
        else:  # Schild mit Horusauge
            sx2 = 0.42 * k + 0.08
            sh = extrude([(-0.28, 0.32), (0.28, 0.32), (0.3, -0.3), (0, -0.5), (-0.3, -0.3)], 0.06, P['lapis']).r(0, 90, 0).t(sx2, 0.98 * k, 0.08)
            sh = sh + torus(0.12, 0.025, 10, 3, P['gold'], 'gold').r(0, 0, 90).s(1, 1, 1.4).t(sx2 + 0.04, 1.0 * k, 0.08) + disc(0.05, 6, P['gold'], 'gold').r(0, 0, -90).t(sx2 + 0.045, 1.0 * k, 0.08)
            fore = fore + sh
        R.add('Fore' + s, fore)
    R.mesh.vary(0.04, 9)
    def kidle(u):
        d = idle_pose(u, k); d['ForeR'] = (-25, 0, 0); d['ForeL'] = (-35, 0, 0); return d
    def kwalk(u):
        d = walk_pose(u, 26, 10, 0.04, k); d['ForeR'] = (-25, 0, 0); d['ForeL'] = (-35, 0, 0); return d
    def attack(u):
        up = env(u, 0.0, 0.35, 0.4, 0.55); dn = env(u, 0.38, 0.55, 0.7, 1.0)
        return {'ArmR': (-150 * up - 40 * dn, 0, -10 * up), 'ForeR': (-30 * up - 20 * dn, 0, 0), 'Chest': (-8 * up + 18 * dn, 10 * up - 15 * dn, 0), 'Hips.t': (0, -0.06 * dn, 0.12 * dn), 'LegL': (-20 * dn, 0, 0), 'LegR': (15 * dn, 0, 0), 'ShinL': (15 * dn, 0, 0), 'ArmL': (-30 * up, 0, 10)}
    def sweep(u):
        w = env(u, 0.0, 0.3, 0.35, 0.45); s2 = env(u, 0.3, 0.55, 0.65, 1.0)
        return {'ArmR': (-70 * (w + s2), 0, -60 * w + 20 * s2), 'ForeR': (-20, 0, 0), 'Chest': (0, 40 * w - 50 * s2, 0), 'Hips': (0, 15 * w - 20 * s2, 0), 'Hips.t': (0, -0.05 * s2, 0.05 * s2)}
    def block(u):
        b = env(u, 0, 0.2, 0.8, 1.0)
        return {'ArmL': (-70 * b, -30 * b, 10 * b), 'ForeL': (-50 * b, 0, 0), 'Chest': (6 * b, -10 * b, 0), 'Hips.t': (0, -0.08 * b, 0), 'LegL': (-15 * b, 0, 0), 'ShinL': (20 * b, 0, 0), 'LegR': (10 * b, 0, 0)}
    R.clip('Idle', 2.8, kidle).clip('Move', 1.0, kwalk).clip('Attack', 1.0, attack, loop=False).clip('Sweep', 1.1, sweep, loop=False).clip('Block', 1.0, block, loop=False)
    R.clip('Hit', 0.4, hit_pose, loop=False).clip('Death', 1.5, lambda u: fall_back(u, k), loop=False)
    return R


# ====================================================================== Sandgolem (Mini-Boss)
def sand_block(r, seed, col, sq=1.0):
    m = ico(r, 1, col, 'solid').jitter(r * 0.2, seed).s(1, sq, 1)
    m.grad(mix(col, '#5a4026', 0.4), col, lo=m.V[:, 1].min(), hi=m.V[:, 1].max())
    m.where(lambda c, n: n[:, 1] > 0.75, P['duene'])
    return m


@creature
def sandgolem():
    R = Rig('SandGolem'); k = biped(R, 3.8)
    R.bone('Core', (0, 1.38 * k, 0.4 * k), 'Chest')
    S1, S2, S3 = '#c79a5a', '#e0bb7a', '#8a6640'
    R.add('Hips', sand_block(0.4 * k, 1, S3, 0.6).t(0, 0.95 * k, 0) + box(0.8 * k, 0.08 * k, 0.6 * k, P['gold'], 'gold').t(0, 1.0 * k, 0))
    for s, sx in (('L', 1), ('R', -1)):
        R.add('Leg' + s, sand_block(0.26 * k, 3 + (sx > 0), S1, 1.3).t(sx * 0.17 * k, 0.75 * k, 0))
        R.add('Shin' + s, sand_block(0.24 * k, 7 + (sx > 0), S2, 1.2).t(sx * 0.16 * k, 0.36 * k, 0.03 * k) + sand_block(0.25 * k, 9, S3, 0.5).t(sx * 0.16 * k, 0.14 * k, 0.12 * k))
    chest = sand_block(0.55 * k, 11, S2, 0.85).s(1.25, 1, 0.95).t(0, 1.45 * k, 0) + sand_block(0.3 * k, 12, S3, 1.0).t(0, 1.25 * k, -0.15 * k)
    ring = torus(0.2 * k, 0.05 * k, 10, 4, P['gold'], 'gold').r(90, 0, 0).t(0, 1.38 * k, 0.48 * k) + disc(0.2 * k, 10, '#2a1a10').r(90, 0, 0).t(0, 1.38 * k, 0.44 * k)
    for j in range(3): chest = chest + glyph(j + 3, 0.16 * k, 0.02 * k, P['lapis']).t((j - 1) * 0.2 * k, 1.62 * k, 0.5 * k)
    R.add('Chest', chest + ring)
    R.add('Core', ico(0.12 * k, 1, P['sonne'], 'sun').t(0, 1.38 * k, 0.5 * k) + crystal(0.06 * k, 0.25 * k, 6, 0.35, 0.35, P['glut'], 'warm').t(0, 1.25 * k, 0.5 * k))
    head = sand_block(0.2 * k, 21, S2, 1.0).t(0, 1.83 * k, 0.08 * k) + box(0.3 * k, 0.05 * k, 0.12 * k, S3).t(0, 1.86 * k, 0.22 * k)
    for sx in (-1, 1): head = head + ico(0.035 * k, 0, P['sonne'], 'sun').s(1.4, 0.7, 0.5).t(sx * 0.08 * k, 1.84 * k, 0.28 * k)
    head = head + extrude([(-0.25 * k, 1.75 * k), (0.25 * k, 1.75 * k), (0.18 * k, 2.05 * k), (-0.18 * k, 2.05 * k)], 0.2 * k, P['lapis']).t(0, 0, -0.04 * k)
    R.add('Head', head)
    for s, sx in (('L', 1), ('R', -1)):
        R.add('Arm' + s, sand_block(0.3 * k, 31 + (sx > 0), S1, 1.0).t(sx * 0.45 * k, 1.62 * k, 0) + sand_block(0.22 * k, 33, S2, 1.4).t(sx * 0.42 * k, 1.38 * k, 0.01 * k))
        R.add('Fore' + s, sand_block(0.24 * k, 35 + (sx > 0), S2, 1.5).t(sx * 0.43 * k, 1.06 * k, 0.04 * k) + sand_block(0.28 * k, 41 + (sx > 0), S3, 1.0).t(sx * 0.45 * k, 0.8 * k, 0.07 * k)
              + torus(0.2 * k, 0.04 * k, 10, 3, P['gold'], 'gold').t(sx * 0.43 * k, 1.0 * k, 0.04 * k))
    R.mesh.vary(0.05, 8)
    base = lambda u: {'Core.s': 1 + 0.1 * max(0, S(u, 3)) ** 4}
    def idle(u):
        d = idle_pose(u, k); d.update(base(u)); d['Chest'] = (3 * S(u), 4 * S(u), 0); return d
    def move(u):
        d = walk_pose(u, 20, 14, 0.08, k); d.update(base(u)); d['Chest'] = (8, -8 * S(u), 0); return d
    def attack(u):  # Faustschlag
        w = env(u, 0, 0.35, 0.4, 0.5); s2 = env(u, 0.4, 0.55, 0.65, 1.0)
        d = base(u); d.update({'ArmR': (-60 * w - 70 * s2, 0, -20 * w), 'ForeR': (-60 * w + 30 * s2, 0, 0), 'Chest': (5 * s2, 30 * w - 40 * s2, 0), 'Hips.t': (0, -0.1 * s2, 0.25 * s2), 'LegL': (-20 * s2, 0, 0)}); return d
    def stomp(u):  # Sandstampfen
        lift = env(u, 0, 0.4, 0.45, 0.55); hit = env(u, 0.45, 0.55, 0.7, 1.0)
        d = base(u); d.update({'LegL': (-70 * lift, 0, 0), 'ShinL': (70 * lift, 0, 0), 'Hips.t': (0, 0.05 * lift - 0.2 * hit, 0), 'Chest': (-10 * lift + 15 * hit, 0, 8 * lift), 'ArmL': (-40 * lift, 0, 40 * lift + 20 * hit), 'ArmR': (-20 * lift, 0, -30 * lift - 20 * hit)}); return d
    def roar(u):
        o = env(u, 0, 0.2, 0.85, 1.0)
        d = base(u); d.update({'Chest': (-25 * o, 0, 0), 'Head': (-20 * o + 4 * S(u, 12) * o, 0, 0), 'ArmL': (-20 * o, 0, 70 * o), 'ArmR': (-20 * o, 0, -70 * o), 'ForeL': (-50 * o, 0, 0), 'ForeR': (-50 * o, 0, 0), 'Core.s': 1 + 0.5 * o}); return d
    def hit(u):
        d = hit_pose(u); d.update(base(u)); return d
    def death(u):  # zerfällt zu Sand
        kn = ease(u / 0.4); f = ease((u - 0.3) / 0.6)
        return {'LegL': (-70 * kn, 0, 0), 'ShinL': (100 * kn, 0, 0), 'LegR': (-70 * kn, 0, 0), 'ShinR': (100 * kn, 0, 0), 'Hips.t': (0, -1.0 * kn * k / 3, 0), 'Chest': (40 * f, 0, 0),
                'ArmL': (-30 * kn, 0, 50 * kn), 'ArmR': (-30 * kn, 0, -50 * kn), 'Root.s': max(0.05, 1 - 0.9 * ease((u - 0.55) / 0.45)), 'Core.s': max(0.05, 1 - f)}
    R.clip('Idle', 3.4, idle).clip('Move', 1.5, move).clip('Attack', 1.4, attack, loop=False).clip('Stomp', 1.5, stomp, loop=False).clip('Roar', 2.2, roar, loop=False)
    R.clip('Hit', 0.5, hit, loop=False).clip('Death', 2.6, death, loop=False)
    return R


# Reihenfolge im Manifest und in der Galerie: Gegner, Mini-Boss, Boss, Tier
_ORDER = ['mumie', 'sandskorpion', 'sandkobra', 'schakal', 'grabgeist', 'grabwaechter', 'skarabaeus_klein', 'sandgolem', 'skarabaeus_koenig', 'fennek']
CREATURES.sort(key=lambda f: _ORDER.index(f.__name__))

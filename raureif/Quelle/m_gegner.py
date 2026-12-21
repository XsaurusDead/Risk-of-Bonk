"""Gegner, Mini-Boss, Boss und Tier der Eisebene. Format wie v2/assets/creatures (Idle, Move, Attack + Zusatzclips)."""
from common import *
from creature import *

CREATURES = []
def creature(fn):
    CREATURES.append(fn); return fn

FUR, FUR2, FUR3, BELLY = '#34445e', '#6f88ab', '#b9cce0', '#e9f1f8'


def leg(top, bot, r1, r2, col, n=5):
    return tube([top, bot], r1, n, col, r_end=r2)


# ====================================================================== Frostwolf
@creature
def frostwolf():
    R = Rig('FrostWolf')
    R.bone('Root', (0, 0, 0))
    R.bone('Body', (0, 0.78, 0), 'Root')
    R.bone('Head', (0, 1.0, 0.62), 'Body')
    R.bone('Jaw', (0, 0.93, 0.82), 'Head')
    R.bone('Tail0', (0, 0.92, -0.62), 'Body')
    R.bone('Tail1', (0, 0.86, -1.0), 'Tail0')
    legs = {'LegFL': (0.2, 0.8, 0.42), 'LegFR': (-0.2, 0.8, 0.42), 'LegBL': (0.2, 0.82, -0.45), 'LegBR': (-0.2, 0.82, -0.45)}
    for nm, h in legs.items():
        R.bone(nm, h, 'Body'); R.bone(nm.replace('Leg', 'Foot'), (h[0], 0.4, h[2] + (0.04 if 'F' in nm[3] else -0.06)), nm)
    # Rumpf
    body = ico(0.42, 1, FUR2).s(0.78, 0.72, 1.45).t(0, 0.8, -0.05) + ico(0.4, 1, FUR2).s(0.9, 0.9, 0.9).t(0, 0.86, 0.32)
    body.jitter(0.025, 3).grad(BELLY, FUR, lo=0.6, hi=1.15).vary(0.06, 2)
    body.where(lambda c, n: n[:, 1] < -0.4, BELLY)
    # Eiskamm auf dem Rücken
    spikes = M()
    for i, z in enumerate(np.linspace(0.45, -0.55, 7)):
        h = 0.32 - abs(z - 0.1) * 0.25
        spikes = spikes + crystal(0.06, h, 5, 0.45, 0.1, P['eis2'] if i % 2 else P['eis'], 'ice').r(-35, 0, (i % 2 - 0.5) * 30).t(0, 1.08 - abs(z) * 0.12, z)
    spikes = spikes + crystal(0.045, 0.22, 5, 0.45, 0.1, P['rune'], 'rune').r(-30, 0, 0).t(0, 1.12, 0.12)
    # Halskrause aus Kristallen
    for k in range(7):
        a_ = -70 + k * 23
        spikes = spikes + crystal(0.05, 0.26, 4, 0.5, 0.1, P['eis2'], 'ice').r(-20, 0, 0).t(0, 0, 0.3).r(0, 0, a_).t(0, 0.92, 0.48)
    R.add('Body', body, spikes)
    # Kopf
    head = ico(0.29, 1, FUR2).s(0.95, 0.85, 1.0).t(0, 1.03, 0.66).grad(FUR3, FUR, lo=0.85, hi=1.28)
    head = head + ico(0.17, 0, BELLY).s(1.3, 0.8, 0.9).t(0, 0.9, 0.7)
    snout = lathe([(0.13, 0), (0.11, 0.2), (0.07, 0.36)], 6, FUR3).r(90, 0, 0).s(1, 0.85, 1).t(0, 0.97, 0.78).jitter(0.01, 4)
    snout = snout + box(0.09, 0.07, 0.06, P['dunkel']).t(0, 1.0, 1.13)
    for sx in (-1, 1):
        head = head + cone(0.08, 0.24, 4, FUR).r(-15, 0, sx * -12).t(sx * 0.13, 1.18, 0.6) + cone(0.05, 0.16, 4, P['fell2']).r(-15, 0, sx * -12).t(sx * 0.13, 1.18, 0.62)
        head = head + box(0.11, 0.05, 0.04, P['rune'], 'rune').r(0, sx * 25, sx * -12).t(sx * 0.12, 1.07, 0.88)
        snout = snout + cone(0.022, 0.08, 3, '#ffffff').r(180, 0, 0).t(sx * 0.07, 0.93, 1.06)
    R.add('Head', head, snout)
    jaw = box(0.17, 0.06, 0.3, BELLY).t(0, 0.86, 0.97).jitter(0.01, 5)
    for sx in (-1, 1): jaw = jaw + cone(0.02, 0.07, 3, '#ffffff').t(sx * 0.06, 0.92, 1.06)
    R.add('Jaw', jaw)
    # Schwanz
    R.add('Tail0', lathe([(0.1, 0), (0.15, 0.2), (0.12, 0.42)], 6, FUR).r(-115, 0, 0).t(0, 0.92, -0.6).vary(0.05))
    R.add('Tail1', lathe([(0.12, 0), (0.1, 0.2), (0, 0.45)], 6, FUR3).r(-130, 0, 0).t(0, 0.86, -0.98) + crystal(0.05, 0.25, 4, 0.5, 0.1, P['eis2'], 'ice').r(-120, 0, 0).t(0, 0.8, -1.2))
    for nm, (x, y, z) in legs.items():
        front = nm[3] == 'F'
        up = leg((x, y, z), (x, 0.42, z + (0.04 if front else -0.06)), 0.14 if front else 0.16, 0.085, FUR) + ico(0.15, 0, FUR2).s(0.9, 1.3, 1.1).t(x * 1.05, y - 0.08, z)
        if not front: up = up + ico(0.15, 0, FUR).s(0.8, 1.2, 1).t(x, 0.72, z - 0.02)
        R.add(nm, up.vary(0.06, 3))
        fz = z + (0.04 if front else -0.06)
        foot = leg((x, 0.42, fz), (x, 0.06, fz + 0.02), 0.085, 0.065, FUR2) + box(0.15, 0.09, 0.2, FUR3).t(x, 0, fz + 0.05) + crystal(0.035, 0.16, 4, 0.5, 0.1, P['eis2'], 'ice').r(-60, 0, 0).t(x, 0.3, fz - 0.06)
        for k in (-1, 0, 1): foot = foot + cone(0.015, 0.05, 3, P['eis2'], 'ice').r(80, 0, 0).t(x + k * 0.04, 0.03, fz + 0.14)
        R.add(nm.replace('Leg', 'Foot'), foot)

    def idle(u):
        return {'Body': (2 * S(u), 0, 0), 'Body.t': (0, 0.012 * S(u, 2), 0), 'Head': (4 * S(u, 1) - 3, 12 * S(u, 1), 0),
                'Jaw': (4 + 4 * max(0, S(u, 2)), 0, 0), 'Tail0': (8 * S(u, 2), 14 * S(u, 2), 0), 'Tail1': (0, 16 * S(u, 2, ) if False else 18 * S(u + 0.1, 2), 0)}
    def move(u):
        d = {'Body.t': (0, 0.05 * abs(S(u)), 0), 'Body': (3 * S(u, 2), 0, 0), 'Head': (-4 * S(u, 2), 0, 0), 'Tail0': (-10, 12 * S(u), 0), 'Tail1': (0, 15 * S(u + 0.15), 0)}
        for nm, ph in [('LegFL', 0), ('LegBR', 0.08), ('LegFR', 0.5), ('LegBL', 0.58)]:
            a = 34 * S(u + ph); d[nm] = (a, 0, 0); d[nm.replace('Leg', 'Foot')] = (-30 * max(0, C(u + ph)) if nm[3] == 'F' else 30 * max(0, C(u + ph)), 0, 0)
        return d
    def attack(u):
        crouch = env(u, 0.0, 0.3, 0.35, 0.5); lunge = env(u, 0.32, 0.5, 0.6, 1.0); bite = env(u, 0.35, 0.5, 0.55, 0.65)
        return {'Body.t': (0, -0.1 * crouch + 0.08 * lunge, 0.45 * lunge), 'Body': (8 * crouch - 10 * lunge, 0, 0),
                'Head': (10 * crouch - 18 * lunge + 15 * bite, 0, 0), 'Jaw': (40 * env(u, 0.25, 0.45, 0.52, 0.6), 0, 0),
                'LegFL': (-25 * lunge + 15 * crouch, 0, 0), 'LegFR': (-25 * lunge + 15 * crouch, 0, 0), 'LegBL': (35 * lunge - 10 * crouch, 0, 0), 'LegBR': (35 * lunge - 10 * crouch, 0, 0),
                'FootBL': (-20 * crouch, 0, 0), 'FootBR': (-20 * crouch, 0, 0), 'Tail0': (-20 * lunge, 0, 0)}
    def howl(u):
        k = env(u, 0.0, 0.25, 0.8, 1.0)
        return {'Body': (-14 * k, 0, 0), 'Body.t': (0, -0.05 * k, -0.08 * k), 'Head': (-55 * k + 4 * S(u, 6) * k, 0, 0), 'Jaw': (30 * k, 0, 0),
                'LegBL': (-25 * k, 0, 0), 'LegBR': (-25 * k, 0, 0), 'FootBL': (40 * k, 0, 0), 'FootBR': (40 * k, 0, 0), 'LegFL': (10 * k, 0, 0), 'LegFR': (10 * k, 0, 0)}
    def hit(u):
        k = env(u, 0, 0.2, 0.3, 1.0)
        return {'Body': (-10 * k, 0, 6 * k), 'Body.t': (0, 0, -0.12 * k), 'Head': (-15 * k, 10 * k, 0), 'Jaw': (20 * k, 0, 0)}
    def death(u):
        k = ease(u / 0.6); s = ease((u - 0.1) / 0.5)
        return {'Root': (0, 0, 88 * s), 'Root.t': (0.35 * s, 0.1 * np.sin(np.pi * min(1, u / 0.6)), 0), 'Head': (25 * k, 0, 0), 'Jaw': (25 * k, 0, 0),
                'LegFL': (-20 * k, 0, 10 * k), 'LegBL': (20 * k, 0, 10 * k), 'Tail0': (30 * k, 0, 0)}
    R.clip('Idle', 2.8, idle).clip('Move', 0.72, move).clip('Attack', 0.9, attack, loop=False)
    R.clip('Howl', 2.0, howl, loop=False).clip('Hit', 0.4, hit, loop=False).clip('Death', 1.4, death, loop=False)
    return R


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


# ====================================================================== Frostritter
@creature
def frostritter():
    R = Rig('FrostKnight'); k = biped(R, 2.15)
    A1, A2, A3, ST = '#24365a', '#3d5583', '#7f97ba', '#b9cbe0'
    # Becken, Beine
    hips = lathe([(0.3, 0.86 * k), (0.34, 1.02 * k), (0.3, 1.12 * k)], 8, A1) + lathe([(0.36, 0.7 * k), (0.32, 0.98 * k)], 8, A2, cap0=False).jitter(0.01, 2)
    hips = hips + box(0.6 * k, 0.09, 0.42 * k, '#c79a3a', 'gold').t(0, 1.06 * k, 0) + crystal(0.05, 0.14, 4, 0.5, 0.5, P['rune'], 'rune').r(90, 0, 0).t(0, 1.1 * k, 0.21 * k)
    R.add('Hips', hips)
    for s, sx in (('L', 1), ('R', -1)):
        R.add('Leg' + s, leg((sx * 0.14 * k, 0.98 * k, 0), (sx * 0.15 * k, 0.54 * k, 0.03 * k), 0.12, 0.1, A1) + ico(0.12, 0, A3).s(1, 1, 1.1).t(sx * 0.15 * k, 0.56 * k, 0.1 * k))
        sh = leg((sx * 0.15 * k, 0.52 * k, 0.03 * k), (sx * 0.15 * k, 0.1, 0.02), 0.11, 0.09, A2) + box(0.2, 0.14, 0.34, A1).t(sx * 0.15 * k, 0, 0.08)
        sh = sh + crystal(0.035, 0.2, 4, 0.5, 0.1, P['eis2'], 'ice').r(-70, 0, 0).t(sx * 0.15 * k, 0.45 * k, -0.05)
        R.add('Shin' + s, sh)
    # Brust
    chest = box(0.62 * k, 0.6 * k, 0.4 * k, A2).t(0, 1.14 * k, 0).taper(1.25, 1.14 * k, 1.74 * k).jitter(0.01, 3)
    chest = chest + box(0.4 * k, 0.4 * k, 0.05, A1).t(0, 1.25 * k, 0.21 * k).taper(1.2) + box(0.5 * k, 0.05, 0.06, A3).t(0, 1.66 * k, 0.21 * k)
    for kk in range(6): chest = chest + box(0.04, 0.025, 0.02, P['rune'], 'rune').r(0, 0, 60 * kk).t(0, 1.45 * k, 0.24 * k).fn(lambda V, kk=kk: V + [0.09 * np.sin(np.radians(60 * kk)), 0.09 * np.cos(np.radians(60 * kk)), 0])
    chest = chest + lathe([(0.24 * k, 0), (0.2 * k, 0.08)], 8, '#e9f1f8').t(0, 1.66 * k, 0)  # Fellkragen
    cape = extrude([(-0.3 * k, 1.68 * k), (0.3 * k, 1.68 * k), (0.42 * k, 0.55 * k), (0.15, 0.45 * k), (0, 0.55 * k), (-0.15, 0.45 * k), (-0.42 * k, 0.55 * k)], 0.05, '#1b2a4c').t(0, 0, -0.24 * k)
    cape.grad('#cfe3f5', '#1b2a4c', lo=0.45 * k, hi=0.75 * k)
    R.add('Chest', chest, cape)
    # Kopf: Helm mit leuchtendem Visier und Eiskamm
    helm = lathe([(0.0, 1.66 * k), (0.17 * k, 1.68 * k), (0.19 * k, 1.85 * k), (0.15 * k, 2.0 * k), (0, 2.06 * k)], 8, A2).jitter(0.008, 4)
    helm = helm + box(0.26 * k, 0.04 * k, 0.05, P['rune'], 'rune').t(0, 1.84 * k, 0.18 * k) + box(0.04, 0.12 * k, 0.04, P['rune'], 'rune').t(0, 1.75 * k, 0.18 * k)
    for j, (h, z) in enumerate([(0.32, 0.05), (0.42, -0.03), (0.3, -0.12)]):
        helm = helm + crystal(0.045, h, 5, 0.45, 0.1, P['eis2'], 'ice').r(-20 - j * 15, 0, 0).t(0, 2.0 * k, z * k)
    for sx in (-1, 1): helm = helm + crystal(0.04, 0.25, 4, 0.5, 0.1, P['eis2'], 'ice').r(0, 0, sx * -60).t(sx * 0.17 * k, 1.9 * k, 0)
    R.add('Head', helm)
    for s, sx in (('L', 1), ('R', -1)):
        pa = ico(0.17 * k, 1, A3).s(1.1, 0.75, 1.1).t(sx * 0.38 * k, 1.62 * k, 0)
        for j in range(3): pa = pa + crystal(0.04, 0.22 + 0.06 * j, 4, 0.5, 0.1, P['eis2'], 'ice').r(0, 0, sx * -(25 + j * 22)).t(sx * (0.38 + 0.05 * j) * k, 1.7 * k, (j - 1) * 0.07)
        R.add('Arm' + s, pa, leg((sx * 0.34 * k, 1.56 * k, 0), (sx * 0.4 * k, 1.22 * k, 0.02 * k), 0.09, 0.08, A1))
        fore = leg((sx * 0.4 * k, 1.22 * k, 0.02 * k), (sx * 0.42 * k, 0.94 * k, 0.04 * k), 0.1, 0.085, A2) + ico(0.075, 0, A3).t(sx * 0.42 * k, 0.9 * k, 0.05 * k)
        if s == 'R':  # Eisschwert, Klinge zeigt nach vorn
            hx, hy, hz = -0.42 * k, 0.9 * k, 0.05 * k
            sw = cyl(0.03, 0.28, 5, col='#5a4030').r(90, 0, 0).t(hx, hy, hz - 0.12) + box(0.36, 0.06, 0.07, '#c79a3a', 'gold').t(hx, hy - 0.03, hz + 0.14)
            sw = sw + extrude([(-0.07, 0), (0.07, 0), (0.06, 1.15), (0, 1.32), (-0.06, 1.15)], 0.035, P['eis2'], 'ice').r(90, 0, 0).t(hx, hy, hz + 0.17)
            sw = sw + box(0.02, 0.02, 1.0, P['rune'], 'rune').t(hx, hy, hz + 0.25)
            fore = fore + sw.r(38, 0, 0, about=np.array([hx, hy, hz]))
        else:  # Drachenschild
            sx2 = 0.42 * k + 0.1
            sh = extrude([(-0.28, 0.25), (0.28, 0.25), (0.3, -0.2), (0, -0.55), (-0.3, -0.2)], 0.06, A2).r(0, 90, 0).t(sx2, 0.98 * k, 0.08)
            sh = sh + extrude([(-0.22, 0.2), (0.22, 0.2), (0.24, -0.17), (0, -0.45), (-0.24, -0.17)], 0.02, A3).r(0, 90, 0).t(sx2 + 0.04, 0.98 * k, 0.08)
            sh = sh + crystal(0.06, 0.26, 6, 0.4, 0.4, P['rune'], 'rune').r(0, 0, -90).t(sx2 + 0.05, 0.96 * k, 0.08)
            fore = fore + sh
        R.add('Fore' + s, fore)
    R.mesh.vary(0.04, 9)

    def attack(u):  # Überkopfhieb
        up = env(u, 0.0, 0.35, 0.4, 0.55); dn = env(u, 0.38, 0.55, 0.7, 1.0)
        return {'ArmR': (-150 * up - 40 * dn, 0, -10 * up), 'ForeR': (-30 * up - 20 * dn, 0, 0), 'Chest': (-8 * up + 18 * dn, 10 * up - 15 * dn, 0),
                'Hips.t': (0, -0.06 * dn, 0.12 * dn), 'LegL': (-20 * dn, 0, 0), 'LegR': (15 * dn, 0, 0), 'ShinL': (15 * dn, 0, 0), 'ArmL': (-30 * up, 0, 10)}
    def sweep(u):  # waagerechter Rundhieb
        w = env(u, 0.0, 0.3, 0.35, 0.45); s = env(u, 0.3, 0.55, 0.65, 1.0)
        return {'ArmR': (-70 * (w + s), 0, -60 * w + 20 * s), 'ForeR': (-20, 0, 0), 'Chest': (0, 40 * w - 50 * s, 0), 'Hips': (0, 15 * w - 20 * s, 0), 'Hips.t': (0, -0.05 * s, 0.05 * s)}
    def block(u):
        b = env(u, 0, 0.2, 0.8, 1.0)
        return {'ArmL': (-70 * b, -30 * b, 10 * b), 'ForeL': (-50 * b, 0, 0), 'Chest': (6 * b, -10 * b, 0), 'Hips.t': (0, -0.08 * b, 0), 'LegL': (-15 * b, 0, 0), 'ShinL': (20 * b, 0, 0), 'LegR': (10 * b, 0, 0)}
    def kidle(u):
        d = idle_pose(u, k); d['ForeR'] = (-12, 0, 0); d['ArmR'] = (-10 + 2 * S(u), 0, -10); d['ForeL'] = (-35, 0, 0); return d
    def kwalk(u):
        d = walk_pose(u, 26, 10, 0.04, k); d['ForeR'] = (-12, 0, 0); d['ForeL'] = (-35, 0, 0); return d
    R.clip('Idle', 2.8, kidle).clip('Move', 1.0, kwalk)
    R.clip('Attack', 1.0, attack, loop=False).clip('Sweep', 1.1, sweep, loop=False).clip('Block', 1.0, block, loop=False)
    R.clip('Hit', 0.4, hit_pose, loop=False).clip('Death', 1.5, lambda u: fall_back(u, k), loop=False)
    return R


# ====================================================================== Schneegeist (schwebt)
@creature
def schneegeist():
    R = Rig('SnowWraith')
    R.bone('Root', (0, 0, 0)); R.bone('Body', (0, 1.0, 0), 'Root'); R.bone('Head', (0, 1.55, 0.05), 'Body')
    R.bone('Tail0', (0, 0.75, -0.05), 'Body'); R.bone('Tail1', (0, 0.35, -0.15), 'Tail0')
    for s, sx in (('L', 1), ('R', -1)):
        R.bone('Arm' + s, (sx * 0.3, 1.38, 0.05), 'Body'); R.bone('Hand' + s, (sx * 0.55, 0.95, 0.25), 'Arm' + s)
    W1, W2, W3 = '#e9f3fb', '#b9d2ea', '#7c9cc8'
    robe = lathe([(0.3, 0.75), (0.36, 1.05), (0.3, 1.35), (0.16, 1.5)], 8, W1).jitter(0.03, 2).grad(W2, W1, lo=0.75, hi=1.5)
    for kk in range(5): robe = robe + crystal(0.04, 0.22, 4, 0.5, 0.1, P['eis2'], 'ice').r(0, 0, 70 - kk * 35).t(0, 1.42, -0.05)
    R.add('Body', robe)
    tail0 = lathe([(0.12, 0.35), (0.26, 0.55), (0.31, 0.76)], 8, W2).jitter(0.03, 3)
    for kk in range(8):
        tail0 = tail0 + extrude([(0, 0), (0.1, -0.25), (-0.06, -0.12)], 0.02, W1).r(0, kk * 45, 0).t(np.sin(kk * 0.785) * 0.26, 0.48, np.cos(kk * 0.785) * 0.26)
    R.add('Tail0', tail0.grad(W3, W2, lo=0.3, hi=0.76))
    R.add('Tail1', lathe([(0, -0.1), (0.08, 0.05), (0.13, 0.35)], 6, W3).jitter(0.02, 4) + crystal(0.04, 0.3, 4, 0.5, 0.1, P['eis2'], 'ice').r(180, 0, 0).t(0, 0.0, -0.15))
    hood = lathe([(0.0, 1.42), (0.22, 1.45), (0.25, 1.62), (0.18, 1.8), (0.05, 1.95), (0, 2.02)], 7, W1).r(-12, 0, 0, about=np.array([0, 1.5, 0])).jitter(0.02, 5)
    hood = hood + ico(0.15, 1, '#0f1c33').s(1, 1.15, 0.45).t(0, 1.6, 0.17)
    for sx in (-1, 1): hood = hood + ico(0.035, 0, P['rune'], 'rune').s(1.4, 0.8, 0.6).t(sx * 0.06, 1.63, 0.22)
    R.add('Head', hood)
    for s, sx in (('L', 1), ('R', -1)):
        R.add('Arm' + s, tube([(sx * 0.3, 1.38, 0.05), (sx * 0.48, 1.15, 0.12), (sx * 0.55, 0.95, 0.25)], 0.09, 6, W2, r_end=0.06)
              + extrude([(0, 0), (0.18, -0.35), (0.05, -0.3)], 0.02, W1).r(0, 90, 0).t(sx * 0.45, 1.2, 0.05))
        hand = M()
        for j in range(3):
            hand = hand + lathe([(0.025, 0), (0.018, -0.12), (0, -0.26)], 4, P['eis2'], 'ice').r(-35, 0, sx * (j - 1) * 18).t(sx * 0.55, 0.95, 0.25)
        R.add('Hand' + s, hand)
    R.mesh.vary(0.04, 3)
    R.lift(0.32)

    def idle(u):
        return {'Body.t': (0, 0.07 * S(u), 0), 'Body': (3 * S(u), 0, 3 * C(u)), 'Tail0': (10 * S(u + 0.15), 0, 8 * C(u + 0.1)), 'Tail1': (16 * S(u + 0.3), 0, 12 * C(u + 0.25)),
                'ArmL': (-10 + 6 * S(u + 0.2), 0, 10), 'ArmR': (-10 + 6 * S(u + 0.4), 0, -10), 'Head': (0, 10 * S(u), 0)}
    def move(u):
        return {'Body.t': (0, 0.05 * S(u, 2), 0), 'Body': (22, 0, 4 * S(u)), 'Tail0': (25 + 8 * S(u, 2), 0, 0), 'Tail1': (30 + 12 * S(u + 0.2, 2), 0, 0),
                'ArmL': (40, 0, 20), 'ArmR': (40, 0, -20), 'Head': (-18, 0, 0)}
    def attack(u):  # doppelter Klauenhieb
        a1 = env(u, 0.05, 0.3, 0.35, 0.55); a2 = env(u, 0.35, 0.6, 0.65, 0.95)
        return {'Body': (12 * (a1 + a2), 20 * a1 - 20 * a2, 0), 'Body.t': (0, 0, 0.25 * (a1 + a2)), 'ArmL': (-80 * a1, 0, 30 - 40 * a1), 'ArmR': (-80 * a2, 0, -30 + 40 * a2),
                'HandL': (-30 * a1, 0, 0), 'HandR': (-30 * a2, 0, 0), 'Head': (10 * (a1 + a2), 0, 0)}
    def cast(u):  # Frosthauch: Hände nach vorn, Kopf zurück, dann ausstoßen
        c = env(u, 0.0, 0.35, 0.8, 1.0); p = env(u, 0.35, 0.5, 0.75, 0.95)
        return {'Body': (-10 * c + 15 * p, 0, 0), 'Head': (-20 * c + 30 * p, 0, 0), 'ArmL': (-60 * c - 20 * p, -20 * c, 20), 'ArmR': (-60 * c - 20 * p, 20 * c, -20),
                'HandL': (-20 * c, 0, 0), 'HandR': (-20 * c, 0, 0), 'Body.t': (0, 0.1 * c, -0.1 * c + 0.15 * p)}
    def death(u):
        f = ease(u)
        return {'Body.t': (0, -0.6 * f, 0), 'Body.s': 1 - 0.9 * ease((u - 0.4) / 0.6), 'Body': (40 * f, 0, 20 * f), 'Head': (30 * f, 0, 0), 'ArmL': (30 * f, 0, 60 * f), 'ArmR': (30 * f, 0, -60 * f)}
    R.clip('Idle', 3.2, idle).clip('Move', 1.2, move).clip('Attack', 1.0, attack, loop=False).clip('Cast', 1.3, cast, loop=False)
    R.clip('Hit', 0.4, lambda u: {'Body': (-20 * env(u, 0, 0.2, 0.3, 1), 0, 0), 'Body.t': (0, 0, -0.2 * env(u, 0, 0.2, 0.3, 1))}, loop=False)
    R.clip('Death', 1.4, death, loop=False)
    return R


# ====================================================================== Frostlaterne (schwebt, Fernkampf)
@creature
def frostlaterne():
    R = Rig('FrostLantern')
    R.bone('Root', (0, 0, 0)); R.bone('Body', (0, 1.0, 0), 'Root'); R.bone('Lid', (0, 1.42, 0), 'Body'); R.bone('Flame', (0, 0.95, 0), 'Body')
    R.bone('Chain0', (0, 0.6, 0), 'Body'); R.bone('Chain1', (0, 0.3, 0), 'Chain0')
    for s, sx in (('L', 1), ('R', -1)): R.bone('Shard' + s, (sx * 0.62, 1.0, 0.1), 'Body')
    G1, G2, M1 = '#d9a648', '#a57a2a', '#41557a'
    frame = lathe([(0.12, 0.55), (0.32, 0.62), (0.34, 0.7), (0.3, 0.72)], 6, M1) + lathe([(0.3, 1.3), (0.36, 1.33), (0.34, 1.4), (0.2, 1.42)], 6, G1, 'gold')
    for kk in range(6):
        frame = frame + box(0.05, 0.62, 0.05, G2, 'gold').t(0, 0.7, 0.31).r(0, kk * 60 + 30, 0)
    glass = lathe([(0.3, 0.71), (0.3, 1.31)], 6, P['eis'], 'ice', cap0=False, cap1=False).s(0.97)
    # Glas vorn offen lassen: vordere Scheibe entfernen
    keep = ~((glass.centers()[:, 2] > 0.15) & (np.abs(glass.centers()[:, 0]) < 0.18))
    glass.F = glass.F[keep]; glass.C = glass.C[keep]; glass.T = glass.T[keep]; glass.B = glass.B[keep]
    for kk in range(4): frame = frame + crystal(0.04, 0.25, 4, 0.5, 0.1, P['eis2'], 'ice').r(0, 0, 70).t(0, 0.66, 0.3).r(0, kk * 90 + 45, 0)
    R.add('Body', frame, glass)
    lid = lathe([(0.24, 0), (0.18, 0.18), (0.05, 0.32), (0, 0.36)], 6, M1).t(0, 1.42, 0) + torus(0.1, 0.025, 8, 3, G1, 'gold').r(90, 0, 0).t(0, 1.85, 0)
    for kk in range(3): lid = lid + crystal(0.035, 0.22, 4, 0.5, 0.1, P['eis2'], 'ice').r(0, 0, 55).t(0, 1.52, 0.16).r(0, kk * 120, 0)
    R.add('Lid', lid)
    flame = lathe([(0.0, -0.25), (0.17, -0.12), (0.18, 0.05), (0.1, 0.2), (0, 0.32)], 6, P['rune'], 'rune').t(0, 0.95, 0)
    for sx in (-1, 1): flame = flame + box(0.06, 0.04, 0.03, '#0b2140').r(0, 0, sx * 20).t(sx * 0.06, 1.0, 0.17)
    flame = flame + box(0.09, 0.03, 0.03, '#0b2140').t(0, 0.9, 0.17)
    R.add('Flame', flame)
    ch0 = M(); ch1 = M()
    for i in range(3): ch0 = ch0 + torus(0.04, 0.012, 6, 3, M1).r(90 * (i % 2), 90 * (i % 2), 0).t(0, 0.55 - i * 0.1, 0)
    for i in range(3): ch1 = ch1 + torus(0.04, 0.012, 6, 3, M1).r(90 * (i % 2), 90 * (i % 2), 0).t(0, 0.27 - i * 0.1, 0)
    ch1 = ch1 + crystal(0.07, 0.3, 5, 0.4, 0.4, P['rune'], 'rune').r(180, 0, 0).t(0, 0.02, 0)
    R.add('Chain0', ch0); R.add('Chain1', ch1)
    for s, sx in (('L', 1), ('R', -1)):
        R.add('Shard' + s, crystal(0.08, 0.5, 5, 0.4, 0.4, P['eis2'], 'ice').r(0, 0, 90 * sx).r(0, -sx * 15, 0).t(sx * 0.62, 1.0, 0.1) + crystal(0.04, 0.2, 4, 0.5, 0.5, P['eis2'], 'ice').r(0, 0, 70 * sx).t(sx * 0.62, 1.15, 0.0))
    R.lift(0.3)

    def idle(u):
        return {'Body.t': (0, 0.08 * S(u), 0), 'Body': (3 * S(u, 1), 0, 4 * C(u)), 'Flame.s': 1 + 0.07 * S(u, 5), 'Lid': (0, 30 * S(u), 0),
                'Chain0': (8 * S(u + 0.2), 0, 6 * C(u + 0.2)), 'Chain1': (12 * S(u + 0.4), 0, 8 * C(u + 0.4)),
                'ShardL.t': (0, 0.06 * S(u + 0.25), 0), 'ShardR.t': (0, 0.06 * S(u + 0.75), 0), 'ShardL': (0, 20 * S(u), 0), 'ShardR': (0, -20 * S(u), 0)}
    def move(u):
        d = idle(u); d['Body'] = (14, 0, 4 * C(u)); d['Chain0'] = (25, 0, 0); d['Chain1'] = (20, 0, 0); return d
    def attack(u):  # Aufladen und Frostfunke abfeuern
        c = env(u, 0.0, 0.5, 0.55, 0.7); f = env(u, 0.5, 0.6, 0.65, 1.0)
        return {'Body': (-10 * c + 15 * f, 0, 0), 'Body.t': (0, 0.1 * c, -0.1 * c + 0.12 * f), 'Lid.t': (0, 0.18 * c, 0), 'Lid': (0, 360 * ease(u), 0), 'Flame.s': 1 + 0.5 * c - 0.3 * f,
                'ShardL.t': (-0.15 * c, 0.1 * c, 0.35 * f), 'ShardR.t': (0.15 * c, 0.1 * c, 0.35 * f), 'ShardL': (0, -40 * f, 0), 'ShardR': (0, 40 * f, 0)}
    def death(u):
        f = ease(u)
        return {'Body.t': (0, -0.9 * ease(u / 0.6), 0), 'Body': (30 * f, 0, 70 * f), 'Flame.s': max(0.01, 1 - f), 'Lid.t': (0.3 * f, 0.4 * f, 0), 'ShardL.t': (0.4 * f, -0.6 * f, 0), 'ShardR.t': (-0.4 * f, -0.6 * f, 0)}
    R.clip('Idle', 3.0, idle).clip('Move', 1.5, move).clip('Attack', 1.1, attack, loop=False)
    R.clip('Hit', 0.4, lambda u: {'Body': (-25 * env(u, 0, 0.2, 0.3, 1), 0, 15 * env(u, 0, 0.2, 0.3, 1)), 'Flame.s': 1 + 0.4 * env(u, 0, 0.2, 0.3, 1)}, loop=False)
    R.clip('Death', 1.2, death, loop=False)
    return R


# ====================================================================== Eisskorpion
@creature
def eisskorpion():
    R = Rig('IceScorpion')
    C1, C2, C3 = '#2b4a78', '#4f78b0', '#9cc4ea'
    R.bone('Root', (0, 0, 0)); R.bone('Body', (0, 0.5, 0), 'Root')
    tails = [(0, 0.6, -0.55), (0, 0.85, -0.85), (0, 1.2, -0.95), (0, 1.5, -0.8), (0, 1.62, -0.5)]
    for i, p in enumerate(tails): R.bone(f'Tail{i}', p, 'Body' if i == 0 else f'Tail{i-1}')
    R.bone('Sting', (0, 1.6, -0.3), 'Tail4')
    for s, sx in (('L', 1), ('R', -1)):
        R.bone('Claw' + s, (sx * 0.3, 0.5, 0.5), 'Body'); R.bone('Pincer' + s, (sx * 0.5, 0.45, 1.05), 'Claw' + s)
        for j, z in enumerate((0.25, -0.05, -0.35)):
            R.bone(f'Leg{s}{j}', (sx * 0.32, 0.5, z), 'Body')
    body = ico(0.42, 1, C2).s(0.95, 0.5, 1.45).t(0, 0.52, 0).jitter(0.02, 2)
    for i, z in enumerate((0.35, 0.05, -0.25)):
        body = body + ico(0.36, 0, C1).s(1.05, 0.35, 0.45).t(0, 0.66, z)
        body = body + crystal(0.06, 0.3 - i * 0.05, 5, 0.45, 0.1, P['eis2'], 'ice').r(-30, 0, 0).t(0.18 * (1 if i % 2 else -1), 0.75, z)
    head = box(0.42, 0.18, 0.25, C1).t(0, 0.45, 0.62)
    for sx in (-1, 1):
        head = head + ico(0.04, 0, P['rune'], 'rune').t(sx * 0.09, 0.62, 0.72) + ico(0.03, 0, P['rune'], 'rune').t(sx * 0.16, 0.6, 0.67)
        head = head + cone(0.035, 0.15, 3, C3).r(80, 0, sx * 10).t(sx * 0.06, 0.48, 0.75)
    R.add('Body', body.grad(C1, C2, lo=0.3, hi=0.8), head)
    for i, p in enumerate(tails):
        nxt = tails[i + 1] if i < len(tails) - 1 else (0, 1.6, -0.3)
        seg = tube([p, nxt], 0.17 - i * 0.02, 6, C2 if i % 2 else C1, r_end=0.14 - i * 0.02)
        seg = seg + crystal(0.04, 0.16, 4, 0.5, 0.1, P['eis2'], 'ice').t(*p).fn(lambda V, p=p: V)
        R.add(f'Tail{i}', seg)
    sting = ico(0.16, 1, C3, 'ice').s(1, 1, 1.2).t(0, 1.6, -0.3) + lathe([(0.07, 0), (0.04, 0.2), (0, 0.42)], 5, P['rune'], 'rune').r(115, 0, 0).t(0, 1.62, -0.2)
    R.add('Sting', sting)
    for s, sx in (('L', 1), ('R', -1)):
        R.add('Claw' + s, tube([(sx * 0.3, 0.5, 0.5), (sx * 0.48, 0.55, 0.78), (sx * 0.5, 0.45, 1.05)], 0.09, 5, C1, r_end=0.08))
        pin = ico(0.18, 1, C2).s(0.8, 0.6, 1.2).t(sx * 0.5, 0.45, 1.2)
        pin = pin + lathe([(0.06, 0), (0.04, 0.2), (0, 0.32)], 4, C3, 'ice').r(80, 0, sx * -15).t(sx * 0.56, 0.45, 1.3) + lathe([(0.05, 0), (0.03, 0.15), (0, 0.26)], 4, C3, 'ice').r(80, 0, sx * 25).t(sx * 0.42, 0.45, 1.3)
        R.add('Pincer' + s, pin)
        for j, z in enumerate((0.25, -0.05, -0.35)):
            R.add(f'Leg{s}{j}', tube([(sx * 0.32, 0.5, z), (sx * 0.66, 0.7, z + 0.08 * (1 - j)), (sx * 1.02, 0.02, z + 0.2 * (1 - j))], 0.065, 4, C1, r_end=0.03) + crystal(0.03, 0.14, 4, 0.5, 0.1, P['eis2'], 'ice').t(sx * 0.66, 0.7, z + 0.08 * (1 - j)))
    R.mesh.vary(0.05, 4)

    def legs(u, amp=18, sp=1):
        d = {}
        for s, sg in (('L', 1), ('R', -1)):
            for j in range(3):
                ph = (j * 0.33 + (0.5 if s == 'R' else 0))
                d[f'Leg{s}{j}'] = (0, amp * S(u * sp + ph), sg * 12 * max(0, C(u * sp + ph)))
        return d
    def idle(u):
        d = {'Body.t': (0, 0.015 * S(u, 2), 0), 'Tail0': (4 * S(u), 0, 0), 'Tail3': (6 * S(u + 0.2), 0, 0), 'Sting': (10 * S(u + 0.3), 0, 0),
             'ClawL': (0, 6 * S(u), 0), 'ClawR': (0, -6 * S(u + 0.3), 0), 'PincerL': (0, 8 * max(0, S(u, 2)), 0), 'PincerR': (0, -8 * max(0, S(u + 0.25, 2)), 0)}
        return d
    def move(u):
        return mergepose({'Body.t': (0, 0.02 * abs(S(u, 2)), 0), 'Body': (0, 4 * S(u), 0), 'Tail0': (3 * S(u, 2), 0, 0)}, legs(u, 22, 2))
    def attack(u):  # Stachelstoß nach vorn
        w = env(u, 0, 0.35, 0.4, 0.5); h = env(u, 0.4, 0.52, 0.6, 1.0)
        return {'Tail0': (-10 * w + 25 * h, 0, 0), 'Tail1': (-15 * w + 20 * h, 0, 0), 'Tail2': (-10 * w + 25 * h, 0, 0), 'Tail3': (-5 * w + 30 * h, 0, 0), 'Sting': (-20 * w + 40 * h, 0, 0),
                'Body': (-6 * w + 8 * h, 0, 0), 'Body.t': (0, 0.04 * w, -0.05 * w + 0.12 * h)}
    def pinch(u):
        o = env(u, 0, 0.3, 0.35, 0.5); c = env(u, 0.35, 0.5, 0.6, 1.0)
        return {'ClawL': (-20 * o + 10 * c, -25 * o + 20 * c, 0), 'ClawR': (-20 * o + 10 * c, 25 * o - 20 * c, 0), 'PincerL': (0, -30 * o + 25 * c, 0), 'PincerR': (0, 30 * o - 25 * c, 0), 'Body.t': (0, 0, 0.15 * c)}
    def death(u):
        f = ease(u / 0.6)
        return mergepose({'Root': (0, 0, 175 * ease((u - 0.1) / 0.6)), 'Root.t': (0, 0.9 * np.sin(np.pi * min(1, u / 0.7)) * 0.5 + 0.55 * f, 0), 'Tail0': (30 * f, 0, 0), 'Tail2': (20 * f, 0, 0)}, legs(u, 30 * (1 - f), 6))
    R.clip('Idle', 2.4, idle).clip('Move', 0.8, move).clip('Attack', 1.0, attack, loop=False).clip('Pinch', 0.8, pinch, loop=False)
    R.clip('Hit', 0.4, lambda u: {'Body': (-12 * env(u, 0, 0.2, 0.3, 1), 0, 10 * env(u, 0, 0.2, 0.3, 1))}, loop=False).clip('Death', 1.3, death, loop=False)
    return R


# ====================================================================== Polarfuchs (Tier)
@creature
def polarfuchs():
    R = Rig('PolarFox')
    W1, W2, W3 = '#f4f8fc', '#d9e4ef', '#b3c4d8'
    R.bone('Root', (0, 0, 0)); R.bone('Body', (0, 0.36, 0), 'Root'); R.bone('Head', (0, 0.45, 0.3), 'Body')
    R.bone('Tail0', (0, 0.42, -0.33), 'Body'); R.bone('Tail1', (0, 0.36, -0.62), 'Tail0')
    legs_ = {'LegFL': (0.09, 0.34, 0.2), 'LegFR': (-0.09, 0.34, 0.2), 'LegBL': (0.09, 0.36, -0.22), 'LegBR': (-0.09, 0.36, -0.22)}
    for nm, h in legs_.items(): R.bone(nm, h, 'Body')
    body = ico(0.2, 1, W1).s(0.8, 0.75, 1.5).t(0, 0.38, -0.02).jitter(0.01, 2) + ico(0.16, 1, W1).t(0, 0.42, 0.18)
    R.add('Body', body.grad(W3, W1, lo=0.25, hi=0.55))
    head = ico(0.13, 1, W1).s(1.0, 0.85, 1.0).t(0, 0.5, 0.36) + lathe([(0.07, 0), (0.05, 0.08), (0.02, 0.16)], 5, W2).r(90, 0, 0).t(0, 0.47, 0.45)
    head = head + ico(0.022, 0, '#1b2230').t(0, 0.475, 0.615)
    for sx in (-1, 1):
        head = head + cone(0.05, 0.12, 4, W1).r(-10, 0, sx * -18).t(sx * 0.07, 0.58, 0.33) + cone(0.03, 0.08, 4, '#f0c9cf').r(-10, 0, sx * -18).t(sx * 0.07, 0.585, 0.345)
        head = head + ico(0.022, 0, '#1b2230').t(sx * 0.055, 0.53, 0.46)
    R.add('Head', head)
    R.add('Tail0', lathe([(0.06, 0), (0.12, 0.15), (0.13, 0.3)], 6, W1).r(-105, 0, 0).t(0, 0.42, -0.33))
    R.add('Tail1', lathe([(0.13, 0), (0.1, 0.15), (0, 0.32)], 6, W2).r(-100, 0, 0).t(0, 0.36, -0.62))
    for nm, (x, y, z) in legs_.items():
        R.add(nm, leg((x, y, z), (x, 0.03, z + 0.01), 0.04, 0.03, W2) + box(0.06, 0.04, 0.09, W3).t(x, 0, z + 0.03))
    R.mesh.vary(0.03, 2)
    def gait(u, amp, bob):
        d = {'Body.t': (0, bob * abs(S(u)), 0), 'Head': (-4 * S(u, 2), 0, 0), 'Tail0': (-5 + 8 * S(u, 2), 10 * S(u), 0), 'Tail1': (0, 14 * S(u + 0.15), 0)}
        for nm, ph in [('LegFL', 0), ('LegBR', 0.1), ('LegFR', 0.5), ('LegBL', 0.6)]: d[nm] = (amp * S(u + ph), 0, 0)
        return d
    def gallop(u):
        d = {'Body.t': (0, 0.06 * abs(S(u)), 0), 'Body': (8 * S(u), 0, 0), 'Tail0': (-15, 0, 0)}
        for nm, ph in [('LegFL', 0), ('LegFR', 0.08), ('LegBL', 0.5), ('LegBR', 0.58)]: d[nm] = (45 * S(u + ph), 0, 0)
        return d
    def eat(u):
        k = env(u, 0, 0.2, 0.8, 1)
        return {'Head': (55 * k + 6 * S(u, 6) * k, 0, 0), 'Body': (10 * k, 0, 0), 'LegFL': (-10 * k, 0, 0), 'LegFR': (-10 * k, 0, 0), 'Tail0': (0, 15 * S(u, 2), 0)}
    def idle(u):
        return {'Head': (3 * S(u), 20 * S(u), 0), 'Tail0': (0, 10 * S(u, 2), 0), 'Tail1': (0, 15 * S(u + 0.1, 2), 0), 'Body.t': (0, 0.004 * S(u, 2), 0)}
    def attack(u):
        k = env(u, 0, 0.3, 0.4, 1)
        return {'Body.t': (0, 0.08 * k, 0.15 * k), 'Head': (20 * k, 0, 0), 'LegBL': (30 * k, 0, 0), 'LegBR': (30 * k, 0, 0), 'LegFL': (-30 * k, 0, 0), 'LegFR': (-30 * k, 0, 0)}
    def death(u):
        f = ease(u / 0.5)
        return {'Root': (0, 0, 85 * f), 'Root.t': (0.12 * f, 0, 0), 'Head': (20 * f, 0, 0), 'LegFL': (-25 * f, 0, 0), 'LegBL': (25 * f, 0, 0)}
    R.clip('Idle', 3.0, idle).clip('Walk', 0.9, lambda u: gait(u, 28, 0.015)).clip('Gallop', 0.45, gallop).clip('Move', 0.45, gallop)
    R.clip('Eating', 3.0, eat).clip('Attack', 0.6, attack, loop=False).clip('Death', 1.0, death, loop=False)
    return R


# ====================================================================== Frostriese (Mini-Boss)
@creature
def frostriese():
    R = Rig('FrostGiant'); k = biped(R, 4.2)
    R.bone('Jaw', (0, 1.72 * k, 0.12 * k), 'Head')
    SK, SK2, SK3, FU, FU2 = '#7c9bc6', '#5c7aa8', '#a9c3e2', '#e9e2d4', '#9b8466'
    # Becken mit Fellschurz
    hips = lathe([(0.34 * k, 0.82 * k), (0.4 * k, 0.95 * k), (0.36 * k, 1.12 * k)], 8, FU2) + box(0.8 * k, 0.1 * k, 0.5 * k, '#5a3f2a').t(0, 1.02 * k, 0)
    for kk in range(8): hips = hips + extrude([(0, 0), (0.12, -0.5), (-0.12, -0.45)], 0.06, FU if kk % 2 else FU2).t(0, 0.95 * k, 0.38 * k).r(0, kk * 45, 0)
    R.add('Hips', hips)
    for s, sx in (('L', 1), ('R', -1)):
        R.add('Leg' + s, leg((sx * 0.14 * k, 0.98 * k, 0), (sx * 0.15 * k, 0.54 * k, 0.03 * k), 0.34, 0.27, SK) + ico(0.27, 1, FU).s(1.1, 0.6, 1.1).t(sx * 0.15 * k, 0.6 * k, 0.03 * k))
        sh = leg((sx * 0.15 * k, 0.52 * k, 0.03 * k), (sx * 0.15 * k, 0.12, 0.05), 0.27, 0.24, SK2) + box(0.5, 0.24, 0.7, SK2).t(sx * 0.15 * k, 0, 0.12)
        sh = sh + lathe([(0.24, 0), (0.25, 0.35)], 7, FU2).t(sx * 0.15 * k, 0.12, 0.05)
        for j in range(3): sh = sh + cone(0.05, 0.1, 4, P['eis2'], 'ice').r(85, 0, 0).t(sx * 0.15 * k + (j - 1) * 0.12, 0.05, 0.42)
        R.add('Shin' + s, sh)
    chest = ico(0.42 * k, 1, SK).s(1.3, 0.95, 0.85).t(0, 1.45 * k, 0.0).jitter(0.03, 2)
    chest = chest + ico(0.3 * k, 1, SK3).s(1.2, 0.75, 0.75).t(0, 1.2 * k, 0.12 * k)
    for sx in (-1, 1): chest = chest + ico(0.24 * k, 1, SK).s(1.2, 0.9, 1.0).t(sx * 0.33 * k, 1.62 * k, 0)
    chest = chest + tube([(0.5 * k, 1.68 * k, 0.1), (0, 1.3 * k, 0.48 * k), (-0.45 * k, 1.0 * k, 0.3 * k)], 0.08 * k, 5, '#5a3f2a')  # Gurt
    for j in range(5): chest = chest + crystal(0.07 * k, (0.25 + 0.06 * (j % 3)) * k, 5, 0.45, 0.1, P['eis2'], 'ice').r(-40, 0, (j - 2) * 22).t((j - 2) * 0.16 * k, 1.75 * k, -0.25 * k)
    R.add('Chest', chest.grad(SK2, SK, lo=1.0 * k, hi=1.8 * k))
    head = ico(0.26 * k, 1, SK).s(1, 1.05, 1).t(0, 1.9 * k, 0.08 * k).jitter(0.02, 4)
    head = head + box(0.34 * k, 0.07 * k, 0.1 * k, SK2).t(0, 1.92 * k, 0.22 * k)  # Stirnwulst
    for sx in (-1, 1):
        head = head + ico(0.04 * k, 0, P['rune'], 'rune').s(1.3, 0.8, 0.6).t(sx * 0.09 * k, 1.89 * k, 0.26 * k)
        head = head + tube([(sx * 0.2 * k, 2.0 * k, 0), (sx * 0.38 * k, 2.12 * k, -0.05 * k), (sx * 0.42 * k, 2.35 * k, -0.12 * k)], 0.06 * k, 5, P['knochen'], r_end=0.015 * k)  # Hörner
    head = head + cone(0.05 * k, 0.12 * k, 4, SK2).r(70, 0, 0).t(0, 1.84 * k, 0.26 * k)
    helm = lathe([(0.26 * k, 1.95 * k), (0.25 * k, 2.05 * k), (0.15 * k, 2.15 * k), (0, 2.18 * k)], 8, P['metall2'])
    R.add('Head', head + helm)
    beard = M()
    for j in range(7):
        x = (j - 3) * 0.06 * k
        beard = beard + lathe([(0.045 * k, 0), (0.03 * k, -0.15 * k), (0, -(0.28 + 0.1 * (3 - abs(j - 3))) * k)], 4, P['eis2'] if j % 2 else '#eef6fd', 'ice').t(x, 1.78 * k, 0.2 * k + 0.02 * abs(j - 3))
    jaw = box(0.3 * k, 0.08 * k, 0.2 * k, SK).t(0, 1.72 * k, 0.15 * k)
    R.add('Jaw', jaw + beard)
    for s, sx in (('L', 1), ('R', -1)):
        R.add('Arm' + s, leg((sx * 0.34 * k, 1.56 * k, 0), (sx * 0.4 * k, 1.22 * k, 0.02 * k), 0.24, 0.2, SK) + ico(0.2 * k, 1, FU).s(1.2, 0.8, 1.1).t(sx * 0.4 * k, 1.66 * k, 0))
        fore = leg((sx * 0.4 * k, 1.22 * k, 0.02 * k), (sx * 0.43 * k, 0.94 * k, 0.05 * k), 0.21, 0.18, SK2) + ico(0.2, 1, SK).s(1.1, 1, 1.2).t(sx * 0.43 * k, 0.9 * k, 0.07 * k)
        fore = fore + lathe([(0.23, 0), (0.24, 0.3)], 7, '#5a3f2a').t(sx * 0.42 * k, 0.98 * k, 0.04 * k)
        if s == 'R':  # Eiskeule
            hx, hy, hz = -0.43 * k, 0.88 * k, 0.1 * k
            club = cyl(0.08, 1.1, 6, col=P['holz2']).t(0, -0.2, 0)
            club = club + lathe([(0.15, 0.8), (0.4, 1.3), (0.45, 1.9), (0.28, 2.3), (0, 2.4)], 7, P['eis3'], 'ice').jitter(0.05, 7)
            for j in range(6): club = club + crystal(0.07, 0.45, 5, 0.4, 0.1, P['eis2'], 'ice').r(0, 0, 75).t(0, 1.4 + 0.15 * j, 0.0).r(0, j * 60, 0)
            club = club + crystal(0.09, 0.5, 5, 0.4, 0.3, P['rune'], 'rune').t(0, 2.2, 0)
            fore = fore + club.r(70, 0, 0).t(hx, hy, hz)
        R.add('Fore' + s, fore)
    R.mesh.vary(0.04, 6)

    def idle(u):
        d = idle_pose(u, k); d['ForeR'] = (-25, 0, 0); d['Jaw'] = (3 + 3 * S(u, 2), 0, 0); d['Chest'] = (4 * S(u), 3 * S(u), 0); return d
    def move(u):
        d = walk_pose(u, 22, 12, 0.06, k); d['ForeR'] = (-25, 0, 0); d['Chest'] = (6, -8 * S(u), 0); return d
    def attack(u):  # Keulenschlag von oben
        up = env(u, 0, 0.4, 0.45, 0.55); dn = env(u, 0.45, 0.6, 0.75, 1.0)
        return {'ArmR': (-160 * up - 30 * dn, 0, -15 * up), 'ForeR': (-40 * up - 25 * dn, 0, 0), 'ArmL': (-60 * up - 20 * dn, 0, 15), 'Chest': (-12 * up + 30 * dn, 15 * up - 10 * dn, 0),
                'Hips.t': (0, -0.15 * dn, 0.25 * dn), 'LegL': (-25 * dn, 0, 0), 'ShinL': (20 * dn, 0, 0), 'LegR': (20 * dn, 0, 0), 'Jaw': (25 * up, 0, 0)}
    def stomp(u):  # Stampfen: Bein heben, Boden erschüttern
        lift = env(u, 0, 0.4, 0.45, 0.55); hit = env(u, 0.45, 0.55, 0.7, 1.0)
        return {'LegL': (-70 * lift, 0, 0), 'ShinL': (70 * lift, 0, 0), 'Hips.t': (0, 0.05 * lift - 0.15 * hit, 0), 'Chest': (-10 * lift + 15 * hit, 0, 8 * lift), 'ArmL': (-40 * lift, 0, 40 * lift + 20 * hit), 'ArmR': (-20 * lift, 0, -30 * lift - 20 * hit), 'Jaw': (25 * hit, 0, 0)}
    def throw(u):  # Eisbrocken werfen (Brocken erscheint als Effekt in der linken Hand)
        w = env(u, 0, 0.45, 0.5, 0.6); t = env(u, 0.5, 0.65, 0.75, 1.0)
        return {'ArmL': (60 * w - 150 * t, 0, 10), 'ForeL': (-60 * w - 10 * t, 0, 0), 'Chest': (-10 * w + 20 * t, -35 * w + 30 * t, 0), 'Hips': (0, -15 * w + 15 * t, 0), 'Hips.t': (0, -0.06 * w, 0.15 * t), 'LegR': (15 * t, 0, 0), 'LegL': (-20 * t, 0, 0)}
    def roar(u):
        k2 = env(u, 0, 0.25, 0.8, 1.0)
        return {'Chest': (-25 * k2, 0, 0), 'Head': (-25 * k2 + 3 * S(u, 10) * k2, 0, 0), 'Jaw': (35 * k2, 0, 0), 'ArmL': (-30 * k2, 0, 60 * k2), 'ArmR': (-30 * k2, 0, -60 * k2), 'ForeL': (-40 * k2, 0, 0), 'ForeR': (-40 * k2, 0, 0), 'Hips.t': (0, -0.1 * k2, 0)}
    def death(u):
        f = ease(u / 0.6); kn = ease(u / 0.35)
        return {'LegL': (-60 * kn, 0, 0), 'ShinL': (90 * kn, 0, 0), 'LegR': (-60 * kn, 0, 0), 'ShinR': (90 * kn, 0, 0), 'Hips.t': (0, -0.75 * kn * k / 2.1, 0),
                'Root': (70 * ease((u - 0.3) / 0.5), 0, 0), 'Root.t': (0, 0, 0.5 * ease((u - 0.3) / 0.5)), 'ArmL': (-40 * f, 0, 30 * f), 'ArmR': (-40 * f, 0, -30 * f), 'Head': (30 * f, 0, 0), 'Jaw': (25 * f, 0, 0)}
    R.clip('Idle', 3.2, idle).clip('Move', 1.4, move).clip('Attack', 1.5, attack, loop=False).clip('Stomp', 1.4, stomp, loop=False)
    R.clip('Throw', 1.5, throw, loop=False).clip('Roar', 2.0, roar, loop=False).clip('Hit', 0.5, hit_pose, loop=False).clip('Death', 2.2, death, loop=False)
    return R


# ====================================================================== Frostkoloss (Endboss der Eisebene)
@creature
def koloss():
    R = Rig('FrostColossus'); k = biped(R, 6.0)
    R.bone('Heart', (0, 1.4 * k, 0.55 * k), 'Chest')
    R.bone('Shards', (0, 1.5 * k, 0), 'Chest')
    R.bone('Crown', (0, 2.02 * k, 0), 'Head')
    R.bone('FistL', (0.44 * k, 0.86 * k, 0.06 * k), 'ForeL'); R.bone('FistR', (-0.44 * k, 0.86 * k, 0.06 * k), 'ForeR')
    I1, I2, I3, ST = '#5f8fc8', '#8fbde8', '#cdeafc', '#3e5878'

    def chunk(r, seed, col=I2, sq=1.0):
        return ice_block(r, seed, col, sq)
    # Becken und Beine aus Gletscherblöcken
    hips = chunk(0.42 * k, 1, I1, 0.6).t(0, 0.95 * k, 0) + chunk(0.3 * k, 2, ST, 0.8).t(0, 0.9 * k, -0.1 * k)
    R.add('Hips', hips)
    for s, sx in (('L', 1), ('R', -1)):
        R.add('Leg' + s, chunk(0.27 * k, 3 + (sx > 0), I1, 1.3).t(sx * 0.17 * k, 0.75 * k, 0) + chunk(0.2 * k, 5, ST, 0.9).t(sx * 0.16 * k, 0.55 * k, 0.05 * k))
        sh = chunk(0.24 * k, 7 + (sx > 0), I2, 1.4).t(sx * 0.16 * k, 0.3 * k, 0.03 * k) + chunk(0.25 * k, 9, I1, 0.5).t(sx * 0.16 * k, 0.07 * k, 0.12 * k)
        for j in range(2): sh = sh + crystal(0.05 * k, 0.22 * k, 5, 0.45, 0.1, I3, 'ice').r(-30, 0, sx * -20).t(sx * (0.2 + 0.05 * j) * k, 0.45 * k, -0.05 * k)
        R.add('Shin' + s, sh)
    # Rumpf: massiger Block, Brustöffnung mit Herzkristall
    chest = chunk(0.58 * k, 11, I2, 0.85).s(1.25, 1, 0.95).t(0, 1.45 * k, 0)
    chest = chest + chunk(0.32 * k, 12, ST, 1.0).t(0, 1.25 * k, -0.15 * k)
    ring = torus(0.2 * k, 0.06 * k, 10, 4, ST).r(90, 0, 0).t(0, 1.4 * k, 0.55 * k) + disc(0.2 * k, 10, '#16263f').r(90, 0, 0).t(0, 1.4 * k, 0.5 * k)
    for j in range(8):
        chest = chest + crystal(0.07 * k, (0.35 + 0.12 * (j % 3)) * k, 5, 0.4, 0.1, I3, 'ice').r(-25, 0, 0).t(0, 0, -0.1 * k).r(0, 0, (j - 3.5) * 22).t(0, 1.85 * k, -0.25 * k)
    R.add('Chest', chest + ring)
    R.add('Heart', crystal(0.13 * k, 0.4 * k, 6, 0.35, 0.35, P['rune'], 'rune').t(0, 1.22 * k, 0.56 * k) + ico(0.09 * k, 1, P['runeh'], 'rune').t(0, 1.4 * k, 0.6 * k))
    shards = M()
    for j in range(6):
        shards = shards + crystal(0.05 * k, 0.25 * k, 5, 0.4, 0.4, I3 if j % 2 else P['rune'], 'ice' if j % 2 else 'rune').r(0, 0, 90).t(0, (0.1 if j % 2 else -0.08) * k, 0.85 * k).r(0, j * 60, 0)
    R.add('Shards', shards.t(0, 1.5 * k, 0))
    head = chunk(0.22 * k, 21, I2, 1.0).t(0, 1.83 * k, 0.08 * k) + box(0.32 * k, 0.06 * k, 0.12 * k, ST).t(0, 1.86 * k, 0.24 * k)
    for sx in (-1, 1): head = head + ico(0.035 * k, 0, P['rune'], 'rune').s(1.4, 0.7, 0.5).t(sx * 0.08 * k, 1.84 * k, 0.3 * k)
    head = head + box(0.18 * k, 0.04 * k, 0.05 * k, P['rune'], 'rune').t(0, 1.74 * k, 0.29 * k)  # Mundspalt (Frostatem)
    R.add('Head', head)
    crown = M()
    for j in range(7):
        a_ = (j - 3) * 26
        crown = crown + crystal(0.05 * k, (0.3 - abs(j - 3) * 0.05) * k, 5, 0.45, 0.1, I3 if j != 3 else P['rune'], 'ice' if j != 3 else 'rune').r(-15, 0, -a_ * 0.6).t(np.sin(np.radians(a_)) * 0.18 * k, 2.0 * k, 0.02 * k + np.cos(np.radians(a_)) * 0.06 * k)
    R.add('Crown', crown)
    for s, sx in (('L', 1), ('R', -1)):
        R.add('Arm' + s, chunk(0.3 * k, 31 + (sx > 0), I1, 1.0).t(sx * 0.45 * k, 1.62 * k, 0) + chunk(0.22 * k, 33, I2, 1.4).t(sx * 0.42 * k, 1.38 * k, 0.01 * k)
              + crystal(0.07 * k, 0.4 * k, 5, 0.4, 0.1, I3, 'ice').r(0, 0, sx * -35).t(sx * 0.55 * k, 1.8 * k, 0) + crystal(0.05 * k, 0.28 * k, 5, 0.4, 0.1, I3, 'ice').r(-20, 0, sx * -60).t(sx * 0.6 * k, 1.72 * k, -0.1 * k))
        R.add('Fore' + s, chunk(0.24 * k, 35 + (sx > 0), I2, 1.5).t(sx * 0.43 * k, 1.06 * k, 0.04 * k) + chunk(0.15 * k, 37, ST, 1.0).t(sx * 0.46 * k, 1.17 * k, -0.08 * k))
        fist = chunk(0.22 * k, 41 + (sx > 0), I1, 1.0).t(sx * 0.45 * k, 0.8 * k, 0.07 * k)
        for j in range(3): fist = fist + crystal(0.045 * k, 0.2 * k, 5, 0.45, 0.2, I3, 'ice').r(90, 0, 0).t(sx * 0.45 * k + (j - 1) * 0.1 * k, 0.86 * k, 0.22 * k)
        R.add('Fist' + s, fist)
    R.mesh.vary(0.05, 8)

    def base(u):
        return {'Shards': (0, 360 * u, 0), 'Heart.s': 1 + 0.08 * max(0, S(u, 3)) ** 4, 'Crown': (0, 0, 0)}
    def idle(u):
        d = idle_pose(u, k); d.update(base(u)); d['Chest'] = (3 * S(u), 4 * S(u), 0); return d
    def move(u):
        d = walk_pose(u, 20, 14, 0.08, k); d.update(base(u)); d['Chest'] = (8, -8 * S(u), 0); return d
    def attack(u):  # 0 Hieb: Rundschlag rechts
        w = env(u, 0, 0.35, 0.4, 0.5); s_ = env(u, 0.4, 0.6, 0.7, 1.0)
        d = base(u); d.update({'ArmR': (-80 * (w + s_), 0, -70 * w + 10 * s_), 'ForeR': (-30 * w, 0, 0), 'Chest': (5 * s_, 35 * w - 45 * s_, 0), 'Hips': (0, 15 * w - 20 * s_, 0), 'Hips.t': (0, -0.1 * s_, 0.2 * s_), 'ArmL': (-20 * s_, 0, 20)}); return d
    def leap(u):  # 1 Sprung: in die Knie, abheben, mit beiden Fäusten landen
        c = env(u, 0, 0.25, 0.3, 0.4); air = env(u, 0.3, 0.45, 0.6, 0.75); land = env(u, 0.7, 0.78, 0.85, 1.0)
        d = base(u); d.update({'Hips.t': (0, -0.4 * c + 0.5 * air - 0.4 * land, 0), 'LegL': (-40 * c + 20 * air - 30 * land, 0, 0), 'LegR': (-40 * c + 20 * air - 30 * land, 0, 0), 'ShinL': (60 * c + 40 * land, 0, 0), 'ShinR': (60 * c + 40 * land, 0, 0),
                  'ArmL': (40 * c - 170 * air - 60 * land, 0, 10), 'ArmR': (40 * c - 170 * air - 60 * land, 0, -10), 'Chest': (15 * c - 15 * air + 35 * land, 0, 0)}); return d
    def volley(u):  # 2 Splittersalve: Arme aufreißen, Splitter schießen nach vorn
        c = env(u, 0, 0.4, 0.5, 0.6); p = env(u, 0.5, 0.6, 0.75, 1.0)
        d = base(u); d.update({'ArmL': (-40 * c - 70 * p, 0, 70 * c - 50 * p), 'ArmR': (-40 * c - 70 * p, 0, -70 * c + 50 * p), 'ForeL': (-20 * c, 0, 0), 'ForeR': (-20 * c, 0, 0), 'Chest': (-15 * c + 15 * p, 0, 0), 'Shards': (0, 360 * u + 720 * c, 0), 'Shards.s': 1 + 0.4 * c - 0.3 * p, 'Heart.s': 1 + 0.4 * c}); return d
    def cast(u):  # 3 Ruf: Arme gen Himmel (Eissturm, Eiszapfenregen, Diener)
        k2 = env(u, 0, 0.35, 0.8, 1.0)
        d = base(u); d.update({'ArmL': (-160 * k2, 0, 25 * k2), 'ArmR': (-160 * k2, 0, -25 * k2), 'ForeL': (-15 * k2, 0, 0), 'ForeR': (-15 * k2, 0, 0), 'Chest': (-15 * k2, 0, 0), 'Head': (-20 * k2, 0, 0), 'Crown.s': 1 + 0.25 * k2, 'Heart.s': 1 + 0.5 * k2, 'Hips.t': (0, -0.15 * k2, 0)}); return d
    def breath(u):  # 4 Frostatem: tief einatmen, nach vorn ausstoßen
        i = env(u, 0, 0.3, 0.35, 0.45); b = env(u, 0.35, 0.45, 0.85, 1.0)
        d = base(u); d.update({'Chest': (-15 * i + 20 * b, 0, 0), 'Head': (-20 * i + 15 * b, 8 * S(u, 3) * b, 0), 'ArmL': (-20 * b, 0, 35 * i + 20 * b), 'ArmR': (-20 * b, 0, -35 * i - 20 * b), 'Hips.t': (0, -0.1 * b, 0)}); return d
    def slam(u):  # Bodenstoß mit beiden Fäusten (Eisdornen-Linie)
        up = env(u, 0, 0.4, 0.45, 0.55); dn = env(u, 0.45, 0.58, 0.75, 1.0)
        d = base(u); d.update({'ArmL': (-150 * up + 30 * dn, 0, 10), 'ArmR': (-150 * up + 30 * dn, 0, -10), 'ForeL': (-30 * up, 0, 0), 'ForeR': (-30 * up, 0, 0), 'Chest': (-15 * up + 50 * dn, 0, 0), 'Hips.t': (0, -0.3 * dn, 0.2 * dn), 'LegL': (-30 * dn, 0, 0), 'LegR': (-30 * dn, 0, 0), 'ShinL': (40 * dn, 0, 0), 'ShinR': (40 * dn, 0, 0)}); return d
    def roar(u):  # Phasenwechsel
        k2 = env(u, 0, 0.2, 0.85, 1.0)
        d = base(u); d.update({'Chest': (-30 * k2, 0, 0), 'Head': (-30 * k2 + 4 * S(u, 12) * k2, 0, 0), 'ArmL': (-20 * k2, 0, 70 * k2), 'ArmR': (-20 * k2, 0, -70 * k2), 'ForeL': (-50 * k2, 0, 0), 'ForeR': (-50 * k2, 0, 0), 'Heart.s': 1 + 0.6 * k2, 'Shards.s': 1 + 0.5 * k2, 'Hips.t': (0, -0.2 * k2, 0)}); return d
    def hit(u):
        d = hit_pose(u); d.update(base(u)); return d
    def death(u):
        kn = ease(u / 0.4); f = ease((u - 0.35) / 0.5)
        d = {'LegL': (-70 * kn, 0, 0), 'ShinL': (100 * kn, 0, 0), 'LegR': (-70 * kn, 0, 0), 'ShinR': (100 * kn, 0, 0), 'Hips.t': (0, -1.0 * kn * k / 3, 0), 'Root': (75 * f, 0, 0), 'Root.t': (0, 0, 0.8 * f),
             'ArmL': (-30 * kn, 0, 50 * kn), 'ArmR': (-30 * kn, 0, -50 * kn), 'Head': (35 * f, 0, 0), 'Heart.s': max(0.05, 1 + 0.6 * kn - 1.5 * f), 'Shards.s': max(0.05, 1 - f), 'Crown': (30 * f, 0, 0)}
        return d
    R.clip('Idle', 3.6, idle).clip('Move', 1.6, move).clip('Attack', 1.4, attack, loop=False).clip('Leap', 2.0, leap, loop=False)
    R.clip('Volley', 1.4, volley, loop=False).clip('Cast', 1.8, cast, loop=False).clip('Breath', 2.4, breath, loop=False).clip('Slam', 1.6, slam, loop=False)
    R.clip('Roar', 2.4, roar, loop=False).clip('Hit', 0.5, hit, loop=False).clip('Death', 2.8, death, loop=False)
    return R


def ice_block(r, seed, col, sq=1.0):
    m = ico(r, 1, col, 'solid').jitter(r * 0.22, seed).s(1, sq, 1)
    m.grad(mix(col, '#2c4466', 0.35), col, lo=m.V[:, 1].min(), hi=m.V[:, 1].max())
    m.snow(0.75, '#eef6fd', 'solid', 0.3, seed)
    return m

"""Chapter 'concert' — "Mosh Pit" (memory: a punk/goth concert together). Miniature heroes (×10) in a
giant concert hall: merch stand, the crowd, the stage with its drum kit and amp stacks, backstage and the
dressing room, the lighting rig high above — and the microphone.

Run:  PART=A … PART=E then ASSEMBLE=1   (or FAST=1 for previews; see zoo.py for the env switches)

Layout (game coords, path towards -z; the hall is x -42 … 42):
  A  foyer + merch stand, flight-case Sokoban with UV tape   z  44 … -14
  B  the mosh pit: crowd-surfing hands, bouncers, subwoofers  z -14 … -56   (barricade top 2.6)
  C  the stage (top 6): pedal-timed light bridge, drum kit    z -56 … -112
  D  backstage + dressing room (escape room)                  z -112 … -150
  E  lighting rig (y 26) back over the stage, zip to the mic   (above C)
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K
import zoo as Z
from zoo import blob, rock, leaf, plant, place, apply_all, sign_board, rot, TAU
import bpy

ONLY = set(os.environ.get('AREAS', '').split(',')) - {''}
FAST = bool(os.environ.get('FAST'))


def want(a):
    return not ONLY or a in ONLY


def materials():
    M = {}
    m = K.mat
    M['floor'] = m('hall_floor', 0x2a2a30, tex='concrete', tile=8, rough=0.7)
    M['wall'] = m('hall_wall', 0x1c1a22, tex='brick', tile=8, rough=0.9)
    M['stage'] = m('stage_floor', 0x1a1a1e, tex='wood_planks', tile=6, rough=0.6)
    M['black'] = m('black', 0x141418, rough=0.4)
    M['grill'] = m('speaker_grill', 0x1e1e22, tex='fabric', tile=0.6, rough=0.9)
    M['tolex'] = m('tolex', 0x18181a, tex='leather', tile=1.2, rough=0.7)
    M['chrome'] = m('chrome', 0xd8dce4, rough=0.12, metal=1.0)
    M['alu'] = m('truss_alu', 0xb8bcc4, tex='metal', tile=2, rough=0.3, metal=0.9)
    M['gold'] = m('gold', 0xe8b84a, rough=0.25, metal=1.0)
    M['cymbal'] = m('cymbal', 0xd8a840, tex='metal', tile=1.0, rough=0.25, metal=1.0)
    M['drumskin'] = m('drum_skin', 0xf0ece0, tex='paper', tile=2, rough=0.6)
    M['drumshell'] = m('drum_shell', 0x8a1a3a, rough=0.2, clearcoat=1.0)
    M['tape'] = m('gaffer', 0xe8d040, rough=0.6)
    M['wood'] = m('wood', 0x8a5a3a, tex='wood_planks', tile=4, rough=0.7)
    M['case'] = m('flight_case', 0x22242a, tex='diamond_plate', tile=1.5, rough=0.5, metal=0.4)
    M['case_edge'] = m('case_edge', 0xc8ccd4, tex='metal', tile=1, rough=0.3, metal=0.9)
    M['card'] = m('cardboard', 0xb88d5c, tex='cardboard', tile=3, rough=0.85)
    M['shirt'] = m('shirt_black', 0x26242a, tex='fabric', tile=1, rough=0.9)
    M['shirt_r'] = m('shirt_red', 0x8a1a24, tex='fabric', tile=1, rough=0.9)
    M['print'] = m('print_white', 0xeeeeee, rough=0.8)
    M['paper'] = m('paper', 0xf2ead8, tex='paper', tile=3, rough=0.8)
    M['skin'] = m('skin', 0xe0b894, rough=0.6)
    M['skin2'] = m('skin_dark', 0x8a5a3a, rough=0.6)
    M['hair'] = m('hair', 0x1a1418, rough=0.8)
    M['hair_p'] = m('hair_pink', 0xe04a9a, rough=0.7)
    M['eye'] = m('eye', 0x0d0b10, rough=0.05, clearcoat=1.0)
    M['eyew'] = m('eye_white', 0xfdfbf4, rough=0.2)
    M['red'] = m('red', 0xc8283a, rough=0.35, clearcoat=0.5)
    M['velvet'] = m('velvet', 0x5a1028, tex='fabric', tile=1, rough=0.9)
    M['neon_p'] = m('neon_pink', 0xff4ab0, emit=0xff3aa8, emit_strength=6.0)
    M['neon_c'] = m('neon_cyan', 0x4af0ff, emit=0x30d8ff, emit_strength=6.0)
    M['neon_v'] = m('neon_violet', 0xa060ff, emit=0x9050ff, emit_strength=5.0)
    M['lens'] = m('lamp_lens', 0xfff0d0, emit=0xfff0c0, emit_strength=8.0)
    M['bulb'] = m('bulbs', 0xfff0c0, emit=0xffe0a0, emit_strength=5.0)
    M['beam'] = m('light_beam', 0x8a6ad0, emit=0x7a50d0, emit_strength=0.8, alpha=0.12)
    M['glass'] = m('glass', 0xcfe6ee, rough=0.05, alpha=0.3)
    M['beer'] = m('beer', 0xe8a030, rough=0.1, alpha=0.75)
    M['foam'] = m('foam', 0xf8f4e8, tex='noise', tile=2, rough=0.7)
    M['plastic'] = m('cup_plastic', 0xe8ecf0, rough=0.2, alpha=0.5)
    M['hint_glow'] = m('hint_glow', 0xd9c2ff, emit=0xb58cff, emit_strength=3.0)
    M['uv'] = m('uv_tape', 0x9cff60, emit=0x7aff40, emit_strength=3.0)
    M['mirror'] = m('mirror', 0xc8d0d8, rough=0.02, metal=1.0)
    M['couch'] = m('couch', 0x3a1a2a, tex='leather', tile=1.5, rough=0.5)
    M['carpet'] = m('carpet', 0x2a1a30, tex='carpet', tile=3, rough=0.9)
    M['locker'] = m('locker', 0x3a3a48, tex='metal', tile=2, rough=0.4, metal=0.5)
    M['reel'] = m('reel', 0xc8c8d4, rough=0.25, metal=0.9, emit=0x3a2a60, emit_strength=0.6)
    M['reel_hub'] = m('reel_hub', 0xffd060, emit=0xffb030, emit_strength=2.0)
    M['film'] = m('film', 0x2a2030, rough=0.3)
    M['denim'] = m('denim', 0x2a3a5a, tex='fabric', tile=0.8, rough=0.9)
    return M


# ====================================================================== props
def speaker_cab(M, pos, w, h, d, cones, yaw=0.0, col=True):
    """A speaker cabinet: tolex box, corner protectors, grill with cone rings, a logo plate."""
    x, y, z = pos
    p = [K.box((w, h, d), (0, h / 2, 0), M['tolex'], bevel=min(0.25, w * 0.05), col=None)]
    p.append(K.box((w * 0.9, h * 0.86, 0.1), (0, h / 2, d / 2 + 0.02), M['grill'], bevel=0.02, col=None))
    for (cx, cy, r) in cones:
        p.append(K.torus(r, r * 0.08, (cx, cy, d / 2 + 0.09), M['black'], seg=20, seg2=4, axis='z'))
        p.append(K.lathe([(0.0, 0), (r * 0.25, 0.02), (r * 0.9, 0.2), (r, 0.22)], (0, 0, 0), M['black'], seg=20, col=None))
        p[-1].rotation_euler = (-math.pi / 2, 0, 0)
        p[-1].location = K.B((cx, cy, d / 2 - 0.15))
        apply_all(p[-1])
    for sx in (-1, 1):
        for sy in (0, 1):
            p.append(K.box((0.5, 0.5, 0.5), (sx * (w / 2 - 0.15), sy * h + (0.15 if sy == 0 else -0.15), d / 2 - 0.15), M['chrome'], bevel=0.12, col=None))
    p.append(K.box((w * 0.3, h * 0.06, 0.06), (0, h * 0.9, d / 2 + 0.1), M['chrome'], bevel=0.02, col=None))
    o = place(p, pos, yaw)
    if col:
        c, s = abs(math.cos(yaw)), abs(math.sin(yaw))
        hx, hz = (w / 2) * c + (d / 2) * s, (w / 2) * s + (d / 2) * c
        K.col_box((x - hx, y, z - hz), (x + hx, y + h, z + hz))
    return o


def flight_case(M, name, pos, size=3.0):
    s = size
    p = [K.box((s - 0.04, s * 0.8, s - 0.04), (0, s * 0.4, 0), M['case'], bevel=0.08, col=None)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            p.append(K.box((0.36, s * 0.8 + 0.04, 0.36), (sx * (s / 2 - 0.16), s * 0.4, sz * (s / 2 - 0.16)), M['case_edge'], bevel=0.06, col=None))
    for yy in (0.05, s * 0.8 - 0.05):
        p.append(K.box((s, 0.12, s), (0, yy, 0), M['case_edge'], bevel=0.03, col=None))
    for sx in (-1, 1):
        p.append(K.box((0.12, 0.3, 0.9), (sx * (s / 2 + 0.02), s * 0.55, 0), M['black'], bevel=0.04, col=None))
    p.append(K.box((s * 0.5, 0.5, 0.04), (0, s * 0.45, s / 2), M['tape'], bevel=0.0, col=None))
    p.append(K.text('FRAGILE', (0, s * 0.45, s / 2 + 0.04), 0.28, M['black'], depth=0.02))
    return place(p, pos, 0, dyn=name)


def crowd_person(M, rr):
    """One fan of the crowd (mostly heads, shoulders and raised arms)."""
    skin = M['skin'] if rr.random() < 0.6 else M['skin2']
    shirt = rr.choice([M['shirt'], M['shirt'], M['shirt_r'], M['denim']])
    hair = M['hair_p'] if rr.random() < 0.15 else M['hair']
    s = rr.uniform(0.9, 1.15)
    p = [K.lathe([(0.0, 0), (0.55 * s, 0.1), (0.62 * s, 0.9), (0.5 * s, 1.5), (0.2 * s, 1.65), (0, 1.66)], (0, 0, 0), shirt, seg=10, col=None)]
    p.append(K.sphere(0.32 * s, (0, 1.95 * s, 0), skin, seg=10, scale=(1, 1.1, 1)))
    p.append(K.sphere(0.34 * s, (0, 2.08 * s, -0.04), hair, seg=10, scale=(1, 0.8, 1)))
    if rr.random() < 0.3:
        for k in range(5):
            p.append(K.cyl(0.07 * s, 0.4, (math.cos(k) * 0.05, 2.3 * s, -0.25 + k * 0.12), hair, seg=5, r2=0.0, col=None))
    for sx in (-1, 1):
        if rr.random() < 0.55:
            p.append(K.tube([(sx * 0.5 * s, 1.4 * s, 0), (sx * 0.7 * s, 2.2 * s, 0.1), (sx * 0.65 * s, 2.9 * s, 0.15)], 0.11 * s, skin, seg=6))
            p.append(K.sphere(0.13 * s, (sx * 0.65 * s, 3.0 * s, 0.15), skin, seg=6))
    return p


def bouncer(M):
    """Security bouncer enemy (~1.9 m): broad black shirt with SECURITY, sunglasses, earpiece."""
    P = [('s', (0, 1.1, 0), (0.55, 0.55, 0.4)), ('s', (0, 0.65, 0), (0.42, 0.45, 0.34)), ('s', (0, 1.72, 0.02), (0.27, 0.3, 0.27))]
    for sx in (-1, 1):
        P.append(('t', [(sx * 0.5, 1.4, 0), (sx * 0.62, 1.0, 0.15), (sx * 0.3, 0.95, 0.38)], 0.14))
        P.append(('t', [(sx * 0.2, 0.4, 0), (sx * 0.22, 0.02, 0.02)], 0.15))
    p = [blob(P, M['shirt'], voxel=0.035, smooth=4, ratio=0.5)]
    p.append(K.sphere(0.25, (0, 1.75, 0.04), M['skin2'], seg=12, scale=(1, 1.15, 1)))
    p.append(K.box((0.44, 0.1, 0.08), (0, 1.82, 0.26), M['black'], bevel=0.03, col=None))
    p.append(K.tube([(0.24, 1.8, 0.0), (0.26, 1.6, 0.1), (0.15, 1.5, 0.22)], 0.015, M['black'], seg=4))
    p.append(K.text('SECURITY', (0, 1.25, 0.42), 0.13, M['print'], depth=0.02))
    p.append(K.text('SECURITY', (0, 1.25, -0.42), 0.13, M['print'], yaw=math.pi, depth=0.02))
    for sx in (-1, 1):
        p.append(K.box((0.2, 0.1, 0.3), (sx * 0.22, 0.05, 0.06), M['black'], bevel=0.04, col=None))
    return place(p, (0, -200, 70), 0, dyn='EN_bouncer')


def drone(M):
    """Rogue roadie drone (~1 m span): body with a camera eye, four rotors on arms, a little tally light."""
    p = [K.lathe([(0.0, 0), (0.32, 0.04), (0.36, 0.2), (0.25, 0.3), (0.0, 0.32)], (0, 0.8, 0), M['case'], seg=14, col=None)]
    p.append(K.sphere(0.12, (0, 0.88, 0.32), M['eye'], seg=10))
    p.append(K.sphere(0.04, (0.04, 0.92, 0.42), M['eyew'], seg=6))
    p.append(K.sphere(0.05, (0, 1.14, 0), M['neon_p'], seg=6))
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        ex, ez = math.cos(a) * 0.62, math.sin(a) * 0.62
        p.append(K.tube([(0, 0.95, 0), (ex, 0.98, ez)], 0.04, M['black'], seg=4))
        p.append(K.cyl(0.06, 0.12, (ex, 0.95, ez), M['chrome'], seg=8, col=None))
        p.append(K.cyl(0.32, 0.02, (ex, 1.08, ez), M['plastic'], seg=14, col=None))
    p.append(K.tube([(-0.15, 0.8, 0), (-0.18, 0.45, 0.05)], 0.03, M['black'], seg=4))
    p.append(K.tube([(0.15, 0.8, 0), (0.18, 0.45, 0.05)], 0.03, M['black'], seg=4))
    return place(p, (0, -200, 80), 0, dyn='EN_drone')


def truss(M, a, b, w=1.2):
    """Square aluminium truss segment from a to b (straight along x or z)."""
    ax = 'x' if abs(b[0] - a[0]) > abs(b[2] - a[2]) else 'z'
    L = abs(b[0] - a[0]) if ax == 'x' else abs(b[2] - a[2])
    mid = [(a[i] + b[i]) / 2 for i in range(3)]
    for sy in (-w / 2, w / 2):
        for sh in (-w / 2, w / 2):
            if ax == 'x':
                K.cyl(0.07, L, (mid[0], mid[1] + sy, mid[2] + sh), M['alu'], seg=6, axis='x', col=None)
            else:
                K.cyl(0.07, L, (mid[0] + sh, mid[1] + sy, mid[2]), M['alu'], seg=6, axis='z', col=None)
    n = max(1, int(L / w))
    for k in range(n + 1):
        t = k / n
        p = [a[i] + (b[i] - a[i]) * t for i in range(3)]
        for sh in (-w / 2, w / 2):
            if ax == 'x':
                K.cyl(0.04, w, (p[0], p[1], p[2] + sh), M['alu'], seg=5, col=None) if False else K.box((0.06, w, 0.06), (p[0], p[1], p[2] + sh), M['alu'], bevel=0.0, col=None)
            else:
                K.box((0.06, w, 0.06), (p[0] + sh, p[1], p[2]), M['alu'], bevel=0.0, col=None)


def moving_head(M, pos, color):
    x, y, z = pos
    K.box((0.9, 0.3, 0.6), (x, y - 0.15, z), M['black'], bevel=0.08, col=None)
    K.lathe([(0.0, 0), (0.45, 0.0), (0.5, 0.7), (0.4, 0.9), (0.0, 0.92)], (x, y - 1.3, z), M['black'], seg=12, col=None)
    K.cyl(0.32, 0.05, (x, y - 1.34, z), color, seg=12, col=None)


def area_A(M):
    K.slab((-44, -2, -14), (44, 0, 46), M['floor'], bevel=0.05)
    # the hall shell (walls + roof); everything is indoors
    K.slab((-44, 0, -160), (-42, 40, 46), M['wall'], bevel=0.05, col=None)
    K.slab((42, 0, -160), (44, 40, 46), M['wall'], bevel=0.05, col=None)
    K.slab((-44, 0, 44), (44, 40, 46), M['wall'], bevel=0.05, col=None)
    K.slab((-44, 40, -160), (44, 41, 46), M['black'], bevel=0.0, col=None)
    K.col_box((-50, -10, -160), (-42, 60, 46), cam=0)
    K.col_box((42, -10, -160), (50, 60, 46), cam=0)
    K.col_box((-50, -10, 44), (50, 60, 50), cam=0)
    # neon sign above the entrance behind the spawn
    K.text('MOSH PIT', (0, 22, 43.8), 4.0, M['neon_p'], depth=0.3, yaw=math.pi)
    K.text('tonight: THE VELVET COFFINS', (0, 17, 43.8), 1.4, M['neon_c'], depth=0.2, yaw=math.pi)
    # merch stand (left): table with cloth skirt, shirts, hoodies, price board
    K.slab((-36, 0, 4), (-16, 9, 18), M['velvet'], bevel=0.1)
    K.slab((-36.3, 9, 3.7), (-15.7, 9.5, 18.3), M['black'], bevel=0.1, col=None)
    rr = random.Random(4)
    for k in range(5):
        x = -33 + k * 4
        K.box((3.0, 0.25, 2.4), (x, 9.6, 8), M['shirt'] if k % 2 else M['shirt_r'], bevel=0.08, col=None)
        K.box((3.0, 0.25, 2.4), (x + 0.2, 9.85, 8.1), M['shirt'], bevel=0.08, col=None)
        K.text(['VC', '666', 'TOUR', 'GOTH', 'VC'][k], (x, 10.0, 8.1), 0.5, M['print'], depth=0.02, upright=False)
    for k in range(6):
        x = -34 + k * 3.4
        K.tube([(x - 1.4, 15, 19.5), (x + 1.4, 15, 19.5)], 0.06, M['chrome'], seg=4)
        sh = [K.extrude([(-1.6, 0), (1.6, 0), (1.6, 2.6), (2.6, 2.0), (2.9, 2.9), (1.4, 3.6), (0.5, 3.3), (-0.5, 3.3), (-1.4, 3.6), (-2.9, 2.9), (-2.6, 2.0), (-1.6, 2.6)], 0, 0.12, M['shirt_r'] if k % 3 == 0 else M['shirt'], bevel=0.02, col=None)]
        sh[0].rotation_euler = (math.pi / 2, 0, 0)
        apply_all(sh[0])
        sh.append(K.text(['VELVET', 'COFFINS', '2026', 'NO\nSLEEP', 'VELVET', 'LOUD'][k], (0, -1.6, 0.0), 0.42, M['print'], depth=0.02, upright=False))
        sh[-1].rotation_euler = (math.pi / 2, 0, 0)
        apply_all(sh[-1])
        place(sh, (x, 15.2, 19.5), 0)
    sign_board((-26, 14, 4.2), 12, 4.4, 'MERCH\nshirts 30 · hoodies 55', 0, M['black'], M['neon_c'], size=1.0)
    K.box((20, 18, 0.4), (-26, 9, 20.2), M['black'], bevel=0.05, col=None)
    K.text('VELVET COFFINS · WORLD TOUR', (-26, 17.5, 19.9), 0.9, M['neon_p'], depth=0.1, yaw=0)
    for k in range(4):
        cols = [M['neon_v'], M['red'], M['neon_c'], M['print']]
        K.box((4.0, 5.6, 0.08), (-33 + k * 4.6, 8.4, 20.45), M['paper'], bevel=0.0, col=None)
        K.box((3.4, 2.6, 0.06), (-33 + k * 4.6, 9.4, 20.52), cols[k], bevel=0.0, col=None)
        K.text(['NO SLEEP', 'VELVET', 'COFFINS', 'TONIGHT'][k], (-33 + k * 4.6, 6.6, 20.52), 0.45, M['black'], depth=0.02)
    K.text('◂ MERCH', (-26, 15.5, 20.5), 1.6, M['neon_c'], depth=0.15)
    K.box((20.4, 0.3, 0.5), (-26, 18.1, 20.4), M['alu'], bevel=0.05, col=None)
    # giant beer cup + a spill, wristbands, ticket stubs, a fallen plectrum
    K.lathe([(2.6, 0), (3.2, 9.5), (3.3, 9.7), (0, 9.7)], (24, 0, 16), M['plastic'], seg=20, col='cyl')
    K.lathe([(2.55, 0.2), (3.0, 7.4), (0, 7.4)], (24, 0, 16), M['beer'], seg=20, col=None)
    K.lathe([(3.0, 0), (3.1, 0.6), (2.0, 1.4), (0, 1.5)], (24, 7.4, 16), M['foam'], seg=20, col=None)
    K.cyl(5, 0.04, (20, 0.01, 8), M['beer'], seg=20, col=None)
    K.torus(2.2, 0.35, (14, 0.35, 26), M['neon_v'], seg=20, seg2=6)
    K.text('VIP', (14, 0.72, 26), 0.8, M['print'], depth=0.04, upright=False)
    pick = K.extrude([(0, -2.2), (1.9, 0.6), (1.4, 1.8), (0, 2.2), (-1.4, 1.8), (-1.9, 0.6)], 0, 0.15, M['red'], bevel=0.05, col=None)
    K.slab((24, 0, 30), (32, 0.04, 33), M['paper'], bevel=0.0, col=None)
    K.text('ADMIT ONE · STANDING', (28, 0.08, 31.5), 0.45, M['black'], depth=0.02, upright=False)
    # speaker stacks either side of the foyer (decor) and a poster wall
    for sx in (-1, 1):
        speaker_cab(M, (sx * 36, 0, 30), 6, 8, 5, [(0, 3.0, 2.2), (0, 6.4, 1.0)], yaw=math.pi / 2 * -sx)
    for k in range(6):
        cols = [M['neon_p'], M['red'], M['neon_c'], M['neon_v'], M['print'], M['shirt_r']]
        K.box((5.2, 7.0, 0.1), (-34 + k * 6, 8, 43.85), M['paper'], bevel=0.0, col=None)
        K.box((4.4, 3.2, 0.06), (-34 + k * 6, 9.2, 43.75), cols[k], bevel=0.0, col=None)
        K.text(['VELVET', 'COFFINS', 'NO SLEEP', 'LOUD', 'TOUR 26', 'SOLD OUT'][k], (-34 + k * 6, 6.2, 43.7), 0.5, M['black'], depth=0.02, yaw=math.pi)
    # ---- the flight-case Sokoban in front of the roller door (grid 3 m; rows z 0 / -3 / -6 / -9)
    for k, (x, z) in enumerate(((-1.5, -3), (1.5, -3))):
        flight_case(M, f'CASE_{k + 1}', (x, 0, z))
    for (x, z) in ((-4.5, -6), (4.5, -6)):
        for j in range(2):
            K.box((2.9, 2.2, 2.9), (x, 1.1 + j * 2.2, z), M['card'], bevel=0.06, col=None)
            K.box((2.92, 0.3, 0.4), (x, 1.9 + j * 2.2, z), M['tape'], bevel=0.0, col=None)
        K.col_box((x - 1.5, 0, z - 1.5), (x + 1.5, 4.4, z + 1.5))
    # the UV-tape crosses (hidden: Eileen's Notice)
    for k, (x, z) in enumerate(((-4.5, -9), (4.5, -9))):
        xp = [K.box((2.8, 0.04, 0.4), (0, 0.03, 0), M['uv'], bevel=0.0, col=None, yaw=math.pi / 4), K.box((2.8, 0.04, 0.4), (0, 0.03, 0), M['uv'], bevel=0.0, col=None, yaw=-math.pi / 4)]
        place(xp, (x, 0, z), 0, dyn=f'HID_mark{k + 1}')
        K.marker(f'mark_{k + 1}', (x, 0, z))
    # the wall to the hall with the roller door (dyn)
    K.slab((-44, 0, -14), (-6, 40, -12), M['wall'], bevel=0.05)
    K.slab((6, 0, -14), (44, 40, -12), M['wall'], bevel=0.05)
    K.slab((-6, 12, -14), (6, 40, -12), M['wall'], bevel=0.05)
    rd = [K.box((12, 12, 0.4), (0, 6, 0), M['alu'], bevel=0.05, col=None)]
    for k in range(20):
        rd.append(K.box((12.1, 0.12, 0.5), (0, 0.3 + k * 0.6, 0), M['case_edge'], bevel=0.0, col=None))
    rd.append(K.text('LOADING · STAGE', (0, 8.5, 0.3), 0.9, M['tape'], depth=0.04))
    place(rd, (0, 0, -12.6), 0, dyn='ROLLER_DOOR')
    sign_board((0, 13.4, -11.7), 9, 1.6, 'CASES ON THE MARKS ▸ DOOR', 0, M['black'], M['tape'], size=0.6)
    K.marker('spawn_nico', (-1.5, 0.1, 36), math.pi)
    K.marker('spawn_eileen', (1.5, 0.1, 36), math.pi)
    K.marker('cp_A', (0, 0.1, 34))
    K.marker('cp_A2', (0, 0.1, 6))
    bouncer(M)


def area_B(M):
    z0, z1 = -14, -56
    K.slab((-8, -2, -18), (8, 0, z0), M['floor'], bevel=0.05)
    K.slab((-44, -6, z1), (44, -2, z0), M['floor'], bevel=0.0)
    K.col_box((-44, -6, z1), (44, -0.4, -18), kill=1, cam=0)
    K.col_box((-44, -6, -18), (-8, -0.4, z0), kill=1, cam=0)
    K.col_box((8, -6, -18), (44, -0.4, z0), kill=1, cam=0)
    # the crowd: a sea of fans (one template, many copies)
    rr = random.Random(8)
    temps = []
    for k in range(6):
        t = place(crowd_person(M, random.Random(k * 11)), (0, 0, 0), 0, static=False)
        temps.append(t)
    for i in range(190):
        x, z = rr.uniform(-41, 41), rr.uniform(-55, -15)
        if abs(x) < 6 and -18 < z < -14:
            continue
        o = K.copy(rr.choice(temps), (x, -1.2 + rr.uniform(-0.2, 0.3), z), yaw=rr.uniform(-0.5, 0.5) + math.pi, scale=rr.uniform(0.92, 1.08))
    for t in temps:
        bpy.data.objects.remove(t)
    # crowd-surf hands (dyn): a pair of raised hands holding a crowd-surf board
    for k in range(3):
        hp = []
        hr = random.Random(k + 40)
        for sx in (-1.2, 0, 1.2):
            for sz in (-0.9, 0.9):
                sk = M['skin'] if hr.random() < 0.6 else M['skin2']
                bx, bz = sx + hr.uniform(-0.2, 0.2), sz + hr.uniform(-0.2, 0.2)
                hp.append(K.tube([(bx * 1.3, -3.6, bz * 1.4), (bx * 1.1, -1.8, bz * 1.1), (bx, -0.3, bz)], 0.2, sk, seg=6))
                hp.append(K.sphere(0.42, (bx, -0.05, bz), sk, seg=10, scale=(1, 0.38, 1.15)))
                for f in range(4):
                    a = f * 0.45 - 0.7
                    hp.append(K.tube([(bx, 0.0, bz), (bx + math.sin(a) * 0.55, 0.12, bz + math.cos(a) * 0.55)], 0.07, sk, seg=4))
                hp.append(K.tube([(bx * 1.1, -1.6, bz * 1.1), (bx * 1.12, -1.2, bz * 1.12)], 0.26, M['shirt'] if hr.random() < 0.5 else M['denim'], seg=6))
        place(hp, (-3 if k % 2 == 0 else 3, 2.4, -22 - k * 11), 0, dyn=f'HANDS_{k + 1}')
    # the barricade (top 2.6) with subwoofers (bounce pads) in front of the stage
    K.slab((-40, -6, z1), (40, 2.6, -50), M['alu'], bevel=0.05)
    for k in range(40):
        K.box((0.12, 3.6, 0.12), (-39 + k * 2, 4.4, -50.1), M['alu'], bevel=0.0, col=None)
    K.box((80, 0.16, 0.16), (0, 6.2, -50.1), M['alu'], bevel=0.0, col=None)
    K.col_box((-40, 2.6, -50.4), (-4, 6.3, -50.0), cam=0)
    K.col_box((4, 2.6, -50.4), (40, 6.3, -50.0), cam=0)
    for k, x in enumerate((-12, 0, 12)):
        speaker_cab(M, (x, 2.6, -53.8), 3.4, 1.2, 3.2, [], yaw=0, col=False)
        K.cyl(1.3, 0.1, (x, 3.82, -53.8), M['black'], seg=18, col=None)
        K.torus(1.35, 0.1, (x, 3.85, -53.8), M['chrome'], seg=18, seg2=4)
        cone = K.lathe([(0.0, 0.05), (0.3, 0.06), (1.1, 0.25), (1.25, 0.28)], (0, 0, 0), M['grill'], seg=18, col=None)
        place([cone], (x, 3.6, -53.8), 0, dyn=f'SUB_{k + 1}')
        K.marker(f'sub_{k + 1}', (x, 3.8, -53.8))
    # a tall speaker stack on the left (photo 1 on top via a sub bounce)
    for j in range(3):
        speaker_cab(M, (-30, 2.6 + j * 4.2, -53.5), 6, 4.2, 4, [(-1.4, 2.1, 1.0), (1.4, 2.1, 1.0)], col=False)
    K.col_box((-33, 2.6, -55.5), (-27, 15.2, -51.5))
    K.marker('photo1', (-30, 16.0, -53.5))
    K.cyl(1.3, 0.1, (-24, 3.82, -53.8), M['black'], seg=18, col=None)
    speaker_cab(M, (-24, 2.6, -53.8), 3.4, 1.2, 3.2, [], col=False)
    cone = K.lathe([(0.0, 0.05), (0.3, 0.06), (1.1, 0.25), (1.25, 0.28)], (0, 0, 0), M['grill'], seg=18, col=None)
    place([cone], (-24, 3.6, -53.8), 0, dyn='SUB_4')
    K.marker('sub_4', (-24, 3.8, -53.8))
    K.marker('cp_B', (0, 0.1, -16))
    K.marker('cp_B2', (0, 2.7, -51.5))


def drum(M, base, r, h, skin_up=True, color=None):
    x, y, z = base
    K.lathe([(r, 0), (r, h), (0, h)], base, color or M['drumshell'], seg=20, col=None)
    K.cyl(r + 0.05, 0.12, (x, y + h - 0.06, z), M['chrome'], seg=20, col=None)
    K.cyl(r + 0.05, 0.12, (x, y, z), M['chrome'], seg=20, col=None)
    K.cyl(r * 0.98, 0.03, (x, y + h, z), M['drumskin'], seg=20, col=None)
    for k in range(8):
        a = k * TAU / 8
        K.box((0.12, h * 0.8, 0.12), (x + math.cos(a) * (r + 0.05), y + h / 2, z + math.sin(a) * (r + 0.05)), M['chrome'], bevel=0.0, col=None)


def area_C(M):
    z0, z1 = -56, -112
    Y = 6
    K.slab((-40, -2, z1), (40, Y, z0), M['stage'], bevel=0.1, col=None)
    K.slab((-40.2, Y - 0.3, z0 - 0.2), (40.2, Y, z0 + 0.3), M['tape'], bevel=0.0, col=None)
    # the open stage lift (z -70 … -80) in the middle: a deep shaft (kill) the light bridge spans
    K.slab((-40, -2, -80), (40, Y, -70), M['black'], bevel=0.0, col=None)
    K.col_box((-40, -8, -80), (40, Y - 2.5, -70), kill=1, cam=0)
    # rebuild the stage around the shaft: front part and back part as separate solids
    K.col_box((-40, -2, -70), (40, Y, z0))
    K.col_box((-40, -2, z1), (40, Y, -80))
    K.slab((-40, Y - 2.6, -80), (40, Y - 2.5, -70), M['neon_v'], bevel=0.0, col=None)
    for k in range(9):
        K.box((0.1, 2.5, 10), (-36 + k * 9, Y - 1.25, -75), M['alu'], bevel=0.0, col=None)
    # the light bridge (dyn beam) at x -2 … 2
    lb = [K.box((4, 0.3, 10.4), (0, 0, 0), M['beam'], bevel=0.0, col=None)]
    for sx in (-2, 2):
        lb.append(K.box((0.1, 0.32, 10.4), (sx, 0, 0), M['neon_c'], bevel=0.0, col=None))
    place(lb, (0, Y - 0.15, -75), 0, dyn='LIGHT_BRIDGE')
    # the two effect pedals (timed buttons) on either side
    for k, z in enumerate((-67, -83)):
        pd = [K.box((2.6, 0.9, 3.4), (0, 0.45, 0), M['red'] if k == 0 else M['neon_v'], bevel=0.2, col=None), K.cyl(0.4, 0.4, (0, 0.9, -0.9), M['chrome'], seg=12, col=None)]
        for j in range(2):
            pd.append(K.cyl(0.25, 0.3, (-0.7 + j * 1.4, 0.9, 1.0), M['black'], seg=10, col=None))
        pd.append(K.text(['FUZZ', 'DELAY'][k], (0, 0.92, 0.2), 0.35, M['print'], depth=0.02, upright=False))
        pd.append(K.sphere(0.12, (0, 0.95, 0.9), M['neon_p'], seg=6))
        place(pd, (5, Y, z), 0)
        K.marker(f'pedal_{k + 1}', (5, Y + 0.9, z))
        K.col_box((3.7, Y, z - 1.7), (6.3, Y + 0.9, z + 1.7))
    K.tube([(5, Y + 0.3, -68.7), (6, Y + 0.1, -72), (6, Y + 0.1, -78), (5, Y + 0.3, -81.3)], 0.12, M['black'])
    # amp stacks left and right (bounce off the top grille? no — decor + photo 2 is on the drum riser)
    for sx in (-1, 1):
        for j in range(2):
            speaker_cab(M, (sx * 24, Y + j * 7, -64), 8, 7, 5, [(-1.8, 1.8, 1.0), (1.8, 1.8, 1.0), (-1.8, 5.2, 1.0), (1.8, 5.2, 1.0)], col=False)
        K.box((8.2, 3.0, 4.6), (sx * 24, Y + 15.5, -64), M['tolex'], bevel=0.2, col=None)
        for k in range(6):
            K.cyl(0.22, 0.3, (sx * 24 - 2.5 + k, Y + 15.8, -61.6), M['gold'], seg=10, axis='z', col=None)
        K.col_box((sx * 24 - 4, Y, -66.5), (sx * 24 + 4, Y + 17, -61.5))
    # monitors (wedges) and the mic stand at the front centre (climax spot)
    for x in (-10, 10):
        K.poly_mesh([(x - 2, Y, -58), (x + 2, Y, -58), (x + 2, Y, -61), (x - 2, Y, -61), (x - 2, Y + 2.2, -61), (x + 2, Y + 2.2, -61)],
                    [(0, 1, 2, 3), (3, 2, 5, 4), (0, 4, 5, 1), (0, 3, 4), (1, 5, 2)], M['tolex'])
        K.col_box((x - 2, Y, -61), (x + 2, Y + 1.2, -58))
    mx, mz = 0, -61
    K.lathe([(1.6, 0), (1.6, 0.15), (0.3, 0.3), (0.25, 0.5), (0.18, 0.6)], (mx, Y, mz), M['black'], seg=16, col=None)
    K.cyl(0.14, 11, (mx, Y + 0.5, mz), M['chrome'], seg=10, col=None)
    K.tube([(mx, Y + 11.4, mz), (mx, Y + 12.2, mz + 0.6), (mx, Y + 12.6, mz + 1.6)], 0.12, M['chrome'], seg=6)
    K.lathe([(0.25, 0), (0.35, 0.6), (0.55, 1.4), (0.6, 2.0), (0.5, 2.5), (0.0, 2.7)], (0, 0, 0), M['black'], seg=14, col=None)
    mic = [K.lathe([(0.25, 0), (0.35, 0.6), (0.5, 1.4), (0.55, 2.0), (0.0, 2.05)], (0, 0, 0), M['black'], seg=14, col=None),
           K.sphere(0.72, (0, 2.5, 0), M['chrome'], seg=16, scale=(1, 1.15, 1))]
    for k in range(6):
        mic.append(K.torus(0.72 * math.sin(math.pi * (k + 1) / 7), 0.03, (0, 2.5 + 0.8 * math.cos(math.pi * (k + 1) / 7), 0), M['black'], seg=16, seg2=3))
    o = place(mic, (0, 0, 0))
    o.rotation_euler = (math.radians(-55), 0, 0)
    apply_all(o)
    o.location = K.B((mx, Y + 12.4, mz + 1.4))
    apply_all(o)
    K.col_cyl((mx, Y, mz), 0.6, 11.5)
    K.marker('mic', (mx, Y, mz + 1.4))
    from zoo import film_reel
    reel = place(film_reel(M), (mx, Y + 16, mz + 1.0), 0, dyn='REEL')
    # drum riser at the back (top 9) with the kit; toms are bounce pads, cymbals spin
    dz = -100
    K.slab((-10, Y, dz - 7), (10, Y + 3, dz + 5), M['black'], bevel=0.1)
    K.slab((-10.2, Y + 2.9, dz - 7.2), (10.2, Y + 3.0, dz + 5.2), M['carpet'], bevel=0.0, col=None)
    K.stairs((-6, Y, dz + 5 + 2.4), 'z-', 3, 1.0, 0.8, 4.0, M['tolex'])
    for sxx in (-8.1, -3.9):
        K.box((0.12, 0.12, 2.6), (sxx, Y + 3.5, dz + 6.2), M['tape'], bevel=0.0, col=None)
    R = Y + 3
    # bass drum lying on its side with the band logo
    K.cyl(3.2, 3.6, (0, R + 3.2, dz - 2), M['drumshell'], seg=24, axis='z', col=None)
    K.cyl(3.1, 3.7, (0, R + 3.2, dz - 2), M['drumskin'], seg=24, axis='z', col=None)
    K.text('VELVET COFFINS', (0, R + 3.4, dz - 0.12), 0.55, M['red'], depth=0.04)
    K.col_box((-3.2, R, dz - 3.8), (3.2, R + 6.4, dz - 0.2))
    for k, (x, z, r, h) in enumerate(((-5.5, dz + 1.5, 1.6, 2.4), (5.5, dz + 1.5, 1.6, 2.4), (-7, dz - 3.5, 2.0, 3.0))):
        drum(M, (x, R + 1.2, z), r, h)
        for sx in (-0.8, 0.8):
            K.cyl(0.08, 1.3, (x + sx, R, z), M['chrome'], seg=6, col=None)
        K.marker(f'tom_{k + 1}', (x, R + 1.2 + h, z))
    for k, (x, z, y) in enumerate(((7.5, dz - 3, R + 8.5), (-2, dz - 6, R + 12))):
        K.cyl(0.1, y - R, (x, R, z), M['chrome'], seg=6, col=None)
        cy = [K.lathe([(0.0, 0.25), (0.6, 0.22), (2.6, 0.02), (2.8, 0.0), (0.0, 0.0)], (0, 0, 0), M['cymbal'], seg=24, col=None)]
        cy.append(K.cyl(0.2, 0.35, (0, 0, 0), M['chrome'], seg=10, col=None))
        place(cy, (x, y, z), 0, dyn=f'CYMBAL_{k + 1}')
        K.marker(f'cymbal_{k + 1}', (x, y, z))
    K.marker('photo2', (-2, R + 13.2, dz - 6))
    # drum throne + sticks
    K.cyl(1.1, 0.5, (0, R + 2.6, dz + 3.4), M['tolex'], seg=16, col=None)
    K.cyl(0.12, 2.6, (0, R, dz + 3.4), M['chrome'], seg=6, col=None)
    for k in range(2):
        st = K.cyl(0.08, 3.4, (0, 0, 0), M['wood'], seg=6, col=None)
        st.rotation_euler = (0.3, 0, 0.8 + k * 0.3)
        st.location = K.B((1.0 + k * 0.4, R + 3.2, dz + 3.0))
        apply_all(st)
    # guitar on a stand stage right, cables, setlist taped to the floor
    gt = [K.extrude([(-1.6, 0), (1.6, 0), (2.0, 1.2), (1.4, 2.4), (1.6, 3.4), (0.9, 4.0), (-0.9, 4.0), (-1.6, 3.4), (-1.4, 2.4), (-2.0, 1.2)], 0, 0.6, M['drumshell'], bevel=0.12, col=None)]
    gt[0].rotation_euler = (math.pi / 2, 0, 0)
    apply_all(gt[0])
    gt.append(K.box((0.5, 7.0, 0.3), (0, -7.4, -0.4), M['wood'], bevel=0.05, col=None))
    gt.append(K.box((0.9, 1.4, 0.35), (0, -11.4, -0.4), M['black'], bevel=0.1, col=None))
    for k in range(6):
        gt.append(K.cyl(0.015, 11, (-0.2 + k * 0.08, -6.0, -0.65), M['chrome'], seg=3, axis='z', col=None) if False else K.box((0.03, 11, 0.03), (-0.2 + k * 0.08, -5.5, -0.65), M['chrome'], bevel=0.0, col=None))
    o = place(gt, (0, 0, 0))
    o.rotation_euler = (math.radians(-12), 0, math.radians(180))
    apply_all(o)
    o.location = K.B((16, Y + 5.2, -90))
    apply_all(o)
    K.col_box((14, Y, -92), (18, Y + 4.6, -88))
    for k in range(5):
        K.tube([(-30 + k * 12, Y + 0.12, -58.5), (-26 + k * 12, Y + 0.12, -66), (-20 + k * 12, Y + 0.12, -69), (-24 + k * 12, Y + 0.12, -90)], 0.18, M['black'])
    # lighting: coloured beams from the rig (decor) and neon on the back wall
    K.slab((-42, 0, z1 - 2), (42, 40, z1), M['velvet'], bevel=0.05, col=None)
    K.text('THE VELVET COFFINS', (0, 30, z1 + 0.3), 4.0, M['neon_p'], depth=0.3)
    for k in range(5):
        x = -24 + k * 12
        b = K.lathe([(0.5, 0), (2.4, 22)], (0, 0, 0), M['beam'], seg=10, col=None, cap=False)
        b.rotation_euler = (math.pi, 0, 0)
        b.location = K.B((x, 34, -70 - k * 3))
        apply_all(b)
    # backstage door at the back right (z -112), opens with the stage pass later
    K.slab((14, Y, z1 - 2), (20, Y + 9, z1), M['black'], bevel=0.0, col=None)
    K.col_box((-42, Y, z1 - 2), (14, 40, z1))
    K.col_box((20, Y, z1 - 2), (42, 40, z1))
    K.col_box((14, Y + 9, z1 - 2), (20, 40, z1))
    sign_board((17, Y + 10.2, z1 + 0.3), 5.6, 1.2, 'BACKSTAGE', 0, M['black'], M['tape'], size=0.6, depth=0.12)
    K.marker('cp_C', (0, Y + 0.1, -59))
    K.marker('cp_C2', (0, Y + 0.1, -85))
    K.marker('smoke', (24, Y, -100))
    # a smoke machine (updraft) to the rig, back right
    K.box((3, 2, 4), (28, Y + 1, -100), M['case'], bevel=0.2)
    K.cyl(0.6, 0.6, (26.3, Y + 1.0, -100), M['black'], seg=10, axis='x', col=None)


def area_D(M):
    Y = 6
    z0, z1 = -114, -150
    K.slab((-42, -2, z1), (42, Y, -112), M['floor'], bevel=0.05)
    K.slab((-42, 0, z1 - 2), (42, 40, z1), M['wall'], bevel=0.0, col=None)
    K.col_box((-50, -10, z1 - 6), (50, 60, z1))
    # corridor: x 10 … 24 from the backstage door down to z -146, cases and cables along it
    K.slab((24, Y, z1), (26, Y + 14, z0), M['wall'], bevel=0.0)
    for k in range(4):
        flight_case(M, f'DECO_{k}', (22.4, Y, -120 - k * 6), 3.0) if False else None
        K.box((3.0, 2.4, 3.0), (22.4, Y + 1.2, -120 - k * 6), M['case'], bevel=0.08)
        K.box((3.02, 0.12, 3.02), (22.4, Y + 2.35, -120 - k * 6), M['case_edge'], bevel=0.02, col=None)
    # the dressing room: x -24 … 6, z -120 … -146, door (breakable panel) at x 6, z -126 … -122
    rx0, rx1, rz0, rz1 = -24, 6, -146, -120
    H = 12
    K.slab((rx0, Y, rz0), (rx0 + 0.6, Y + H, rz1), M['velvet'], bevel=0.02)
    K.slab((rx0, Y, rz0), (rx1, Y + H, rz0 + 0.6), M['velvet'], bevel=0.02)
    K.slab((rx0, Y, rz1 - 0.6), (rx1, Y + H, rz1), M['velvet'], bevel=0.02)
    K.slab((rx1 - 0.6, Y, rz0), (rx1, Y + H, -126), M['velvet'], bevel=0.02)
    K.slab((rx1 - 0.6, Y, -122), (rx1, Y + H, rz1), M['velvet'], bevel=0.02)
    K.slab((rx1 - 0.6, Y + 8, -126), (rx1, Y + H, -122), M['velvet'], bevel=0.02)
    K.slab((rx0 - 0.5, Y + H, rz0 - 0.5), (rx1 + 0.5, Y + H + 0.6, rz1 + 0.5), M['black'], bevel=0.02)
    dp = [K.box((0.4, 8, 4), (0, 4, 0), M['black'], bevel=0.06, col=None), K.text('DRESSING ROOM', (0.25, 6.4, 0), 0.32, M['print'], yaw=math.pi / 2, depth=0.02)]
    dp.append(K.extrude([(-0.6, -0.6), (0.6, -0.6), (0, 0.6)], 0, 0.05, M['gold'], bevel=0.0, col=None) if False else K.box((0.1, 0.6, 0.6), (0.25, 7.3, 0), M['gold'], bevel=0.02, col=None))
    for k in range(4):
        dp.append(K.box((0.05, 0.04, 2.6), (0.23, 2.4 + k * 0.5, 0.2 - k * 0.3), M['case_edge'], bevel=0.0, col=None))
    place(dp, (rx1 - 0.3, Y, -124), 0, dyn='BRK_door')
    K.slab((rx0 + 0.6, Y, rz0 + 0.6), (rx1 - 0.6, Y + 0.05, rz1 - 0.6), M['carpet'], bevel=0.0, col=None)
    # mirror with bulbs + make-up counter on the north wall
    K.slab((-20, Y, rz0 + 0.6), (-6, Y + 3.2, rz0 + 3.0), M['black'], bevel=0.1)
    K.slab((-19.5, Y + 4.5, rz0 + 0.62), (-6.5, Y + 9.5, rz0 + 0.7), M['mirror'], bevel=0.0, col=None)
    for k in range(14):
        K.sphere(0.28, (-19.5 + k * 1.0, Y + 9.8, rz0 + 0.85), M['bulb'], seg=8)
    for k in range(5):
        K.sphere(0.28, (-19.8, Y + 4.7 + k * 1.2, rz0 + 0.85), M['bulb'], seg=8)
        K.sphere(0.28, (-6.2, Y + 4.7 + k * 1.2, rz0 + 0.85), M['bulb'], seg=8)
    for k, x in enumerate((-18, -15, -11)):
        K.lathe([(0.3, 0), (0.32, 1.2), (0.15, 1.5), (0.18, 1.9), (0, 1.95)], (x, Y + 3.2, rz0 + 1.8), [M['red'], M['black'], M['neon_v']][k], seg=10, col=None)
    # the setlist taped to the west wall: 8 songs; three have a star only visible with Notice
    sx, sz = rx0 + 0.65, -133
    K.box((0.05, 8.4, 5.4), (sx, Y + 6.6, sz), M['paper'], bevel=0.0, col=None)
    K.box((0.06, 0.5, 1.8), (sx + 0.02, Y + 10.8, sz), M['tape'], bevel=0.0, col=None)
    K.text('SETLIST', (sx + 0.05, Y + 10.0, sz), 0.55, M['black'], yaw=math.pi / 2, depth=0.02)
    songs = ['1 BLACK VELVET', '2 GRAVE NEW WORLD', '3 NO SLEEP', '4 COFFIN DANCE', '5 KISS ME, DEAD', '6 MOSH TILL DAWN', '7 TWO OF US', '8 ENCORE?']
    stars = (2, 5, 7)
    for k, sng in enumerate(songs):
        y = Y + 9.0 - k * 0.82
        K.text(sng, (sx + 0.05, y, sz + 2.3), 0.4, M['black'], yaw=math.pi / 2, depth=0.02, align='LEFT')
        if (k + 1) in stars:
            st = K.text('*', (0, 0, 0), 0.9, M['hint_glow'], depth=0.05, dyn=f'HID_star{k + 1}')
            st.rotation_euler = (math.pi / 2, 0, math.pi / 2)
            st.location = K.B((sx + 0.1, y - 0.15, sz + 2.75))
    K.text('code = starred songs', (sx + 0.05, Y + 2.0, sz), 0.32, M['red'], yaw=math.pi / 2, depth=0.02)
    K.marker('setlist', (sx + 3.0, Y, sz))
    # couch, guitar case (Nico: bonk it open? no — decor), rack of clothes, the pass locker
    K.slab((-22, Y, -128), (-17, Y + 2.2, -120.8), M['couch'], bevel=0.4)
    K.slab((-23.4, Y, -128), (-22, Y + 4.2, -120.8), M['couch'], bevel=0.4)
    K.slab((-22, Y + 2.2, -121.6), (-17, Y + 4, -120.8), M['couch'], bevel=0.3)
    K.box((7, 1.0, 2.2), (-3, Y + 0.5, -137), M['tolex'], bevel=0.3)
    K.box((6.6, 0.2, 2.0), (-3, Y + 1.05, -137), M['gold'], bevel=0.0, col=None)
    K.tube([(-12, Y + 9, -141), (-4, Y + 9, -141)], 0.08, M['chrome'], seg=4)
    for k in range(5):
        K.box((1.4, 4.2, 0.2), (-11 + k * 1.6, Y + 6.8, -141), [M['shirt'], M['velvet'], M['shirt_r'], M['shirt'], M['denim']][k], bevel=0.05, col=None)
    lx, lz = 2.0, -143.2
    K.slab((lx - 2, Y, lz - 2), (lx + 2, Y + 9, lz + 1.4), M['locker'], bevel=0.1)
    ld = [K.box((3.6, 8.4, 0.15), (0, 4.2, 0), M['locker'], bevel=0.04, col=None)]
    for k in range(5):
        ld.append(K.box((2.6, 0.12, 0.05), (0, 7.0 + k * 0.25, 0.1), M['black'], bevel=0.0, col=None))
    ld.append(K.box((0.8, 1.2, 0.12), (1.2, 4.2, 0.12), M['chrome'], bevel=0.03, col=None))
    place(ld, (lx, Y + 0.3, lz + 1.5), 0, dyn='LOCKER_door')
    K.marker('lock_locker', (lx, Y, lz + 3.2))
    pp = [K.box((1.4, 2.0, 0.08), (0, 1.0, 0), M['print'], bevel=0.04, col=None), K.box((1.2, 0.6, 0.09), (0, 1.5, 0), M['neon_p'], bevel=0.0, col=None),
          K.text('AAA', (0, 0.8, 0.06), 0.45, M['black'], depth=0.02), K.tube([(-0.5, 2.0, 0), (0, 2.9, 0), (0.5, 2.0, 0)], 0.05, M['red'], seg=4)]
    place(pp, (lx, Y + 2.6, lz), 0, dyn='PASS')
    K.marker('pass', (lx, Y + 2.6, lz))
    # stage-access gate to the rig lift at the corridor end (pass reader = socket)
    K.slab((10, Y, -152), (24, Y + 14, -150.2), M['wall'], bevel=0.0, col=None)
    K.box((1.0, 2.2, 0.6), (12, Y + 2.4, -146.6), M['black'], bevel=0.1)
    K.box((0.6, 0.4, 0.1), (12, Y + 2.9, -146.25), M['neon_c'], bevel=0.0, col=None)
    K.marker('reader', (12, Y, -145.2))
    gp = [K.box((8, 9, 0.4), (0, 4.5, 0), M['alu'], bevel=0.05, col=None), K.text('RIG LIFT · AAA ONLY', (0, 6.6, 0.25), 0.5, M['tape'], depth=0.03)]
    place(gp, (18, Y, -146.4), 0, dyn='GATE_rig')
    # the rig lift (dyn) behind the gate: rides up to the rig (top 26)
    lp = [K.box((5, 0.4, 4), (0, 0, 0), M['case'], bevel=0.05, col=None)]
    for sx in (-2.4, 2.4):
        lp.append(K.box((0.15, 1.6, 4), (sx, 0.8, 0), M['alu'], bevel=0.0, col=None))
    place(lp, (18, Y + 0.2, -149.0), 0, dyn='RIG_LIFT')
    for sx in (15.2, 20.8):
        K.box((0.3, 22, 0.3), (sx, Y + 11, -151.0), M['alu'], bevel=0.0, col=None)
    K.marker('cp_D', (17, Y + 0.1, -116))
    K.marker('cp_D2', (12, Y + 0.1, -140))


def area_E(M):
    """The lighting rig (catwalk top 26) running from the lift back over the stage to the front."""
    Y = 26
    # catwalk segments (plank + truss + rails), with gaps; ziplines are set in the chapter
    segs = [((14, -146), (22, -116)), ((8, -112), (14, -96)), ((-6, -92), (2, -84)), ((-8, -78), (8, -72))]
    for (a, b) in segs:
        (xa, za), (xb, zb) = a, b
        x0, x1 = min(xa, xb), max(xa, xb)
        z0, z1 = min(za, zb), max(za, zb)
        K.slab((x0, Y - 0.4, z0), (x1, Y, z1), M['case'], bevel=0.05)
        truss(M, ((x0 + x1) / 2, Y - 1.2, z0), ((x0 + x1) / 2, Y - 1.2, z1))
        for k in range(int((z1 - z0) / 6) + 1):
            zz = z0 + k * 6
            moving_head(M, (x0 + 0.6, Y - 1.8, zz), [M['neon_p'], M['neon_c'], M['neon_v']][k % 3])
    # ceiling chains
    for (x, z) in ((18, -140), (18, -120), (11, -104), (-2, -88), (0, -75)):
        K.box((0.1, 14, 0.1), (x, Y + 7, z), M['chrome'], bevel=0.0, col=None)
    # the photo on a light (hidden ledge) — no: photo 3 sits at the end of the rig over the crowd
    K.box((6, 0.4, 3.2), (17, Y - 0.2, -102), M['case'], bevel=0.05, dyn='HID_rigplank', col=None)
    moving_head(M, (21.5, Y + 0.2, -102), M['neon_c'])
    K.slab((20, Y - 0.4, -104), (23, Y, -100), M['case'], bevel=0.05)
    K.marker('photo3', (21.5, Y + 0.9, -102))
    # a hanging light bar (dyn) ferries between rig segments 3 and 4
    lb = [K.box((4, 0.4, 3), (0, 0, 0), M['case'], bevel=0.05, col=None)]
    for k in range(3):
        lb.append(K.lathe([(0.0, 0), (0.35, 0.0), (0.4, 0.6), (0.0, 0.62)], (-1.3 + k * 1.3, -0.8, 0), M['black'], seg=10, col=None))
        lb.append(K.cyl(0.3, 0.05, (-1.3 + k * 1.3, -0.84, 0), [M['neon_p'], M['neon_c'], M['neon_v']][k], seg=10, col=None))
    for sx in (-1.9, 1.9):
        lb.append(K.box((0.08, 12, 0.08), (sx, 6, 0), M['chrome'], bevel=0.0, col=None))
    place(lb, (-2, Y - 0.2, -81), 0, dyn='LIGHT_BAR')
    K.marker('zip1', (18, Y + 2.3, -116.6))
    K.marker('zip2', (12, Y + 2.3, -96.6))
    K.marker('zip3', (-1, Y + 2.3, -84.6))
    K.marker('zip_mic', (0, Y + 2.3, -78))
    K.marker('cp_E', (18, Y + 0.1, -146))
    K.marker('cp_E2', (0, Y + 0.1, -75))
    drone(M)


def build():
    K.reset()
    Z._POSTS.clear()
    M = materials()
    for a in 'ABCDE':
        if want(a):
            globals()['area_' + a](M)
    return M


REFS = {'A': [(0, 0, 34), (0, 0, 0)], 'B': [(0, 0, -16), (0, 2.6, -51.5)], 'C': [(0, 6, -60), (5, 6, -67)], 'D': [(17, 6, -116), (-10, 6, -133)], 'E': [(18, 26, -140)]}
SHOTS = {
    'A': [((0, 8, 40), (0, 6, 0)), ((-10, 6, 2), (-26, 9, 12)), ((6, 4, 0), (0, 2, -10))],
    'B': [((0, 8, -12), (0, 3, -50)), ((-14, 6, -44), (-26, 8, -54))],
    'C': [((0, 14, -54), (0, 10, -90)), ((10, 10, -70), (0, 8, -100)), ((-6, 9, -64), (0, 14, -60))],
    'D': [((2, 10, -122), (-20, 8, -140)), ((-16, 9, -128), (-24, 10, -133))],
    'E': [((24, 30, -150), (6, 24, -96))],
}

if __name__ == '__main__':
    if os.environ.get('PART'):
        ONLY.clear()
        ONLY.add(os.environ['PART'])
        build()
        Z.save_part('concert', os.environ['PART'])
        sys.exit(0)
    if os.environ.get('ASSEMBLE'):
        Z.assemble('concert', 'ABCDE', ao_edge=14.0)
        sys.exit(0)
    build()
    if not os.environ.get('NORENDER'):
        refs = []
        for a in REFS:
            if want(a):
                refs += REFS[a]
        Z.mannequins(refs)
        sel = os.environ.get('SHOTS')
        shots = []
        for a in sorted(SHOTS):
            if want(a):
                shots += [(f'{a}{i}', s) for i, s in enumerate(SHOTS[a])]
        if sel:
            shots = [s for s in shots if s[0] in sel.split(',')]
        for tag, sh in shots:
            K.render(f'concert_{tag}', [sh], res=(960, 540), samples=int(os.environ.get('SAMPLES', 12)), sun=(50, 35), sky=(0.1, 0.08, 0.15), strength=1.0, world=0.6)

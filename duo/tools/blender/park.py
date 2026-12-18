"""Chapter 'park' — "Thrill Seekers" (memory: a day at Phantasialand; themed lands, not copied).

Run:  /tmp/claude-0/s/311929795216/scratchpad/bl/bin/python duo/tools/blender/park.py
Env:  AREAS=A,B  FAST=1  SHOTS=A0,B1  NORENDER=1  SAMPLES=16   (see zoo.py)

Layout (game coords, the path runs towards -z):
  A  1920s Berlin boulevard + giant carousel          z  36 … -48
  B  Asian temple garden: koi pond, gongs, pagoda     z -48 … -122
  C  Wild-West town + saloon (escape room 1)          z -122 … -200
  D  mine: hay-less Sokoban trench + mine carts       z -200 … -244
  E  desert canyon: tumbleweeds, steam vent, mesa     z -244 … -320
  F  haunted mansion dark ride (escape room 2)        z -320 … -398   (floor 12)
  G  the wooden rollercoaster (climax)                z -398 … -490   (floor 12)
Helpers (blob, rock, leaf, place, sign_board, …) and the phone-budget kit wrappers come from zoo.py.
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K
import zoo as Z
from zoo import blob, rock, leaf, plant, place, apply_all, sign_board, lamp_post, bench, rot, TAU
import bpy

ONLY = set(os.environ.get('AREAS', '').split(',')) - {''}
FAST = bool(os.environ.get('FAST'))


def want(a):
    return not ONLY or a in ONLY


# ====================================================================== materials (≤ ~45)
def materials():
    M = {}
    m = K.mat
    M['pave'] = m('pave', 0xa8a095, tex='cobble', tile=7, rough=0.8)
    M['walk'] = m('sidewalk', 0xcfc6b4, tex='tiles_large', tile=6, rough=0.75)
    M['cream'] = m('facade_cream', 0xe8dcc0, tex='plaster', tile=6, rough=0.9)
    M['ochre'] = m('facade_ochre', 0xd9a860, tex='plaster', tile=6, rough=0.9)
    M['rose'] = m('facade_rose', 0xd8a0a0, tex='plaster', tile=6, rough=0.9)
    M['sage'] = m('facade_sage', 0xa8b898, tex='plaster', tile=6, rough=0.9)
    M['trim'] = m('stone_trim', 0xeee6d4, tex='stone', tile=5, rough=0.7)
    M['slate'] = m('slate_roof', 0x4a4e5a, tex='roof', tile=4, rough=0.6)
    M['iron'] = m('iron', 0x3a3f44, tex='metal', tile=3, rough=0.4, metal=0.6)
    M['brass'] = m('brass', 0xd4a84a, rough=0.25, metal=1.0)
    M['gold'] = m('gold', 0xe8b84a, rough=0.2, metal=1.0, emit=0x3a2a00, emit_strength=0.3)
    M['glass'] = m('glass', 0xcfe6ee, rough=0.05, alpha=0.3)
    M['window'] = m('window_warm', 0x6a5a3a, emit=0xffc070, emit_strength=0.9, rough=0.2)
    M['glow'] = m('glow_warm', 0xffe2a8, emit=0xffcf80, emit_strength=4.0)
    M['bulb'] = m('bulbs', 0xfff0c0, emit=0xffe0a0, emit_strength=6.0)
    M['red'] = m('red_lacquer', 0xb8282a, tex='plastic', tile=2, rough=0.35, clearcoat=0.6)
    M['white'] = m('white_paint', 0xf2efe6, tex='plastic', tile=2, rough=0.4)
    M['blue'] = m('carousel_blue', 0x2a5aa8, tex='plastic', tile=2, rough=0.35, clearcoat=0.5)
    M['stripe'] = m('awning', 0xc84a3a, tex='fabric', tile=1.0, rough=0.8)
    M['wood'] = m('wood', 0x9a6a42, tex='wood_planks', tile=5, rough=0.7)
    M['timber'] = m('timber', 0x5a3a26, tex='wood_grain', tile=3, rough=0.7)
    M['paper'] = m('paper', 0xf2ead8, tex='paper', tile=3, rough=0.8)
    M['black'] = m('black', 0x1b1a1e, rough=0.35)
    M['eye'] = m('eye', 0x0d0b10, rough=0.05, clearcoat=1.0)
    M['eyew'] = m('eye_white', 0xfdfbf4, rough=0.2)
    M['leaf'] = m('leaf', 0x4f8a3a, tex='leaves', tile=6, rough=0.7)
    M['bark'] = m('bark', 0x6a5444, tex='bark', tile=5, rough=0.9)
    M['rock'] = m('rock', 0x9a8f84, tex='stone', tile=9, rough=0.9)
    M['water'] = m('water', 0x2f7f86, tex='water', tile=10, rough=0.05, alpha=0.82)
    M['plaster'] = m('white_plaster', 0xf0ece2, tex='plaster', tile=6, rough=0.9)
    M['tile_roof'] = m('tile_roof', 0x3a4048, tex='roof', tile=3, rough=0.5)
    M['blossom'] = m('blossom', 0xf4b4cc, tex='leaves', tile=3, rough=0.7)
    M['gravel'] = m('gravel', 0xd8d2c4, tex='sand', tile=4, rough=0.9)
    M['jade'] = m('jade', 0x3a9a7a, rough=0.3, clearcoat=0.4)
    M['dirt'] = m('dirt', 0xb88a5a, tex='dirt', tile=8, rough=0.95)
    M['plank'] = m('weathered', 0xa08060, tex='wood_planks', tile=4, rough=0.85)
    M['adobe'] = m('adobe', 0xd49a6a, tex='plaster', tile=5, rough=0.95)
    M['sand'] = m('sand', 0xe0b07a, tex='sand', tile=10, rough=0.95)
    M['canyon'] = m('canyon_rock', 0xc0704a, tex='stone', tile=12, rough=0.9)
    M['cactus'] = m('cactus', 0x4a8a4a, tex='lettuce', tile=2, rough=0.7)
    M['damask'] = m('damask', 0x3a2840, tex='damask', tile=4, rough=0.8)
    M['dark_wood'] = m('dark_wood', 0x3a2418, tex='wood_grain', tile=3, rough=0.6)
    M['ghost'] = m('ghost', 0xd8f0ff, emit=0x9ad8ff, emit_strength=1.2, alpha=0.6)
    M['candle'] = m('candle', 0xf4ecd8, rough=0.6)
    M['flame'] = m('flame', 0xffd070, emit=0xffa030, emit_strength=8.0)
    M['carpet'] = m('carpet', 0x6a1a24, tex='carpet', tile=3, rough=0.9)
    M['coaster'] = m('coaster_wood', 0xc8a070, tex='wood_grain', tile=3, rough=0.75)
    M['rail'] = m('rail_steel', 0xb8bcc4, tex='metal', tile=2, rough=0.3, metal=0.9)
    M['hint_glow'] = m('hint_glow', 0xd9c2ff, emit=0xb58cff, emit_strength=3.0)
    M['reel'] = m('reel', 0xc8c8d4, rough=0.25, metal=0.9, emit=0x3a2a60, emit_strength=0.6)
    M['reel_hub'] = m('reel_hub', 0xffd060, emit=0xffb030, emit_strength=2.0)
    M['film'] = m('film', 0x2a2030, rough=0.3)
    M['lantern'] = m('paper_lantern', 0xf2b45a, emit=0xff9a30, emit_strength=1.4, rough=0.7)
    M['pond'] = m('pond', 0x2a6a5a, tex='water', tile=8, rough=0.05, alpha=0.85)
    M['koi_o'] = m('koi_orange', 0xf2702a, rough=0.3, clearcoat=0.6)
    M['koi_w'] = m('koi_white', 0xf4ece4, rough=0.3, clearcoat=0.6)
    M['crow'] = m('crow', 0x22222a, tex='zoo_feather', tile=0.4, rough=0.6)
    M['hat'] = m('hat', 0x8a5a32, tex='leather', tile=0.6, rough=0.7)
    M['bottle_g'] = m('bottle_green', 0x2a6a3a, rough=0.05, alpha=0.75)
    M['bottle_b'] = m('bottle_brown', 0x6a3a1a, rough=0.05, alpha=0.75)
    M['bottle_a'] = m('bottle_amber', 0xc08a2a, rough=0.05, alpha=0.75)
    M['mirror'] = m('mirror', 0xc8d0d8, rough=0.02, metal=1.0)
    M['rust'] = m('rust', 0x8a5a3a, tex='rust', tile=2, rough=0.7, metal=0.4)
    M['canyon_dark'] = m('canyon_dark', 0x8a4a32, tex='stone', tile=10, rough=0.9)
    M['twig'] = m('twig', 0x9a7a4a, rough=0.9)
    M['bone'] = m('bone', 0xeee4cc, rough=0.6)
    M['dead_grass'] = m('dead_grass', 0x5a5a3a, tex='grass', tile=8, rough=0.95)
    M['stone_dark'] = m('stone_dark', 0x3a3a44, tex='stone', tile=6, rough=0.85)
    M['window_violet'] = m('window_violet', 0x3a2a5a, emit=0x7a4ac0, emit_strength=1.2)
    M['floor_wood'] = m('floor_wood', 0x4a2e1e, tex='wood_planks', tile=5, rough=0.5)
    M['floor_tile'] = m('floor_tile', 0x6a6070, tex='checker', tile=2.4, rough=0.4)
    M['painting'] = m('painting', 0x3a3a2a, tex='noise', tile=2, rough=0.8)
    M['skin'] = m('portrait_skin', 0xd8c0a8, rough=0.7)
    M['cobweb'] = m('cobweb', 0xe8e8ee, alpha=0.35, rough=0.9)
    return M


# ====================================================================== AREA A: boulevard + carousel
def facade(M, x, z0, z1, h, side, wall, shop, seed):
    """A 1920s town-house front on the boulevard (side -1 = west row facing +x, +1 = east row facing -x)."""
    rr = random.Random(seed)
    fx = x                       # facade plane
    d = -side                    # outward normal x
    zc = (z0 + z1) / 2
    w = abs(z1 - z0)
    K.slab((min(fx, fx + side * 6), 0, min(z0, z1)), (max(fx, fx + side * 6), h, max(z0, z1)), wall, bevel=0.05)
    # ground floor: shop window, door, awning, sign
    K.slab((fx + d * 0.1 - 0.3, 0, zc - w / 2 + 0.6), (fx + d * 0.1 + 0.3, 1.0, zc + w / 2 - 0.6), M['trim'], bevel=0.1, col=None)
    K.slab((fx + d * 0.05 - 0.1, 1.0, zc - w * 0.35), (fx + d * 0.05 + 0.1, 5.4, zc + w * 0.15), M['window'], bevel=0.0, col=None)
    K.slab((fx + d * 0.2 - 0.2, 0.9, zc - w * 0.37), (fx + d * 0.2 + 0.2, 5.6, zc - w * 0.33), M['dark_wood'], bevel=0.05, col=None)
    K.slab((fx + d * 0.2 - 0.2, 0.9, zc + w * 0.13), (fx + d * 0.2 + 0.2, 5.6, zc + w * 0.17), M['dark_wood'], bevel=0.05, col=None)
    K.slab((fx + d * 0.15 - 0.15, 0, zc + w * 0.22), (fx + d * 0.15 + 0.15, 5.0, zc + w * 0.4), M['dark_wood'], bevel=0.05, col=None)
    K.sphere(0.15, (fx + d * 0.4, 2.5, zc + w * 0.25), M['brass'], seg=8)
    # striped awning (a tilted slab with a scalloped edge)
    aw = K.box((2.6, 0.12, w * 0.6), (0, 0, 0), M['stripe'], bevel=0.04, col=None)
    aw.rotation_euler = (0, side * math.radians(-18), 0)
    aw.location = K.B((fx + d * 1.25, 6.2, zc - w * 0.1))
    apply_all(aw)
    for k in range(int(w * 0.6 / 0.8)):
        K.sphere(0.32, (fx + d * 2.5, 5.75, zc - w * 0.4 + 0.4 + k * 0.8), M['stripe'], seg=6, scale=(0.3, 1, 1))
    sign_board((fx + d * 0.3, 7.6, zc), w * 0.7, 1.3, shop, -side * math.pi / 2, M['dark_wood'], M['gold'], size=0.7, depth=0.2)
    # upper storeys: windows with frames, sills, some balconies
    floors = int((h - 9) / 5.5)
    for f in range(floors):
        y = 10 + f * 5.5
        K.slab((fx + d * 0.25 - 0.25, y - 2.0, min(z0, z1)), (fx + d * 0.25 + 0.25, y - 1.6, max(z0, z1)), M['trim'], bevel=0.08, col=None)
        nwin = 3
        for k in range(nwin):
            wz = zc - w / 2 + w * (k + 0.5) / nwin
            K.slab((fx + d * 0.05 - 0.08, y - 1.2, wz - 1.0), (fx + d * 0.05 + 0.08, y + 1.6, wz + 1.0), M['window'] if rr.random() < 0.55 else M['glass'], bevel=0.0, col=None)
            K.slab((fx + d * 0.2 - 0.18, y - 1.4, wz - 1.25), (fx + d * 0.2 + 0.18, y - 1.15, wz + 1.25), M['trim'], bevel=0.05, col=None)
            K.slab((fx + d * 0.2 - 0.18, y + 1.6, wz - 1.25), (fx + d * 0.2 + 0.18, y + 2.0, wz + 1.25), M['trim'], bevel=0.05, col=None)
            for s in (-1.15, 1.15):
                K.slab((fx + d * 0.18 - 0.14, y - 1.2, wz + s - 0.12), (fx + d * 0.18 + 0.14, y + 1.6, wz + s + 0.12), M['trim'], bevel=0.04, col=None)
            K.slab((fx + d * 0.18 - 0.1, y + 0.2, wz - 1.0), (fx + d * 0.18 + 0.1, y + 0.32, wz + 1.0), M['white'], bevel=0.0, col=None)
            K.slab((fx + d * 0.18 - 0.1, y - 1.2, wz - 0.06), (fx + d * 0.18 + 0.1, y + 1.6, wz + 0.06), M['white'], bevel=0.0, col=None)
        if f == 0 and rr.random() < 0.7:
            bz = zc - w / 2 + w * (1.5) / nwin
            K.slab((fx + d * 0.6 - 0.6, y - 1.6, bz - 1.8), (fx + d * 0.6 + 0.6, y - 1.3, bz + 1.8), M['trim'], bevel=0.08, col=None)
            for k in range(9):
                K.cyl(0.05, 1.0, (fx + d * 1.15, y - 1.3, bz - 1.6 + k * 0.4), M['iron'], seg=5, col=None)
            K.box((0.1, 0.1, 3.4), (fx + d * 1.15, y - 0.3, bz), M['iron'], bevel=0.0, col=None)
            for k in range(3):
                K.sphere(0.25, (fx + d * 1.0, y - 1.1, bz - 1.2 + k * 1.2), M['blossom'] if k % 2 else M['red'], seg=6)
    # cornice + mansard roof with dormers
    K.slab((fx + d * 0.6 - 0.6, h - 0.6, min(z0, z1) - 0.2), (fx + d * 0.6 + 0.6, h + 0.2, max(z0, z1) + 0.2), M['trim'], bevel=0.15, col=None)
    rx0, rx1 = (fx, fx + side * 6)
    K.poly_mesh([(fx, h + 0.2, z0), (fx, h + 0.2, z1), (fx + side * 2.4, h + 5, z1), (fx + side * 2.4, h + 5, z0)], [(0, 1, 2, 3)], M['slate'])
    for k in range(2):
        dz = zc - w / 4 + k * w / 2
        K.box((1.6, 2.2, 1.8), (fx + side * 1.0, h + 2.0, dz), M['slate'], bevel=0.1, col=None)
        K.slab((fx + side * 1.0 + d * 0.8 - 0.05, h + 1.4, dz - 0.6), (fx + side * 1.0 + d * 0.8 + 0.05, h + 2.6, dz + 0.6), M['window'], bevel=0.0, col=None)
    if rr.random() < 0.6:
        K.box((1.2, 3.0, 1.2), (fx + side * 3.5, h + 3.5, zc + rr.uniform(-2, 2)), M['rose'], bevel=0.1, col=None)


def litfass(M, base):
    """Berlin advertising column (Litfaßsäule) with posters and a domed cap; top at 4.9."""
    x, y, z = base
    K.lathe([(1.9, 0), (1.9, 0.35), (1.6, 0.53), (1.6, 4.0), (1.85, 4.15), (1.85, 4.4)], base, M['iron'], seg=18, col=None)
    K.lathe([(1.62, 0.53), (1.62, 4.0)], base, M['paper'], seg=18, col=None, cap=False)
    cols = [M['red'], M['blue'], M['gold'], M['blossom'], M['white']]
    for k in range(5):
        a = k * TAU / 5
        p = K.box((0.08, 1.7, 1.3), (0, 0, 0), cols[k], bevel=0.0, col=None)
        p.rotation_euler = (0, 0, -a)
        p.location = K.B((x + math.cos(a) * 1.65, y + 2.0 + (k % 2) * 0.9, z + math.sin(a) * 1.65))
        apply_all(p)
    K.lathe([(1.95, 0), (1.95, 0.25), (1.2, 0.5), (0.0, 0.55)], (x, y + 4.4, z), M['iron'], seg=18, col=None)
    K.lathe([(0.35, 0), (0.3, 0.3), (0.0, 0.6)], (x, y + 4.95, z), M['gold'], seg=10, col=None)
    K.col_cyl(base, 1.95, 4.9)


def tin_soldier(M):
    """Wind-up tin toy soldier enemy (~1.3 m): drum body, shako hat, key on the back. Faces +z."""
    p = [K.lathe([(0.32, 0), (0.34, 0.1), (0.34, 0.7), (0.3, 0.75), (0.0, 0.75)], (0, 0.45, 0), M['red'], seg=14, col=None)]
    p.append(K.lathe([(0.26, 0), (0.28, 0.32), (0.0, 0.34)], (0, 1.2, 0), M['white'], seg=12, col=None))
    p.append(K.lathe([(0.24, 0), (0.24, 0.42), (0.28, 0.46), (0.0, 0.47)], (0, 1.5, 0), M['black'], seg=12, col=None))
    p.append(K.sphere(0.07, (0, 1.95, 0.05), M['gold'], seg=8))
    p.append(K.box((0.36, 0.06, 0.12), (0, 1.52, 0.22), M['black'], bevel=0.02, col=None))
    for sx in (-1, 1):
        p.append(K.cyl(0.1, 0.45, (sx * 0.14, 0.0, 0), M['blue'], seg=8, col=None))
        p.append(K.box((0.16, 0.08, 0.26), (sx * 0.14, 0.04, 0.05), M['black'], bevel=0.03, col=None))
        p.append(K.cyl(0.08, 0.6, (sx * 0.4, 0.75, 0), M['red'], seg=8, col=None))
        p.append(K.sphere(0.07, (sx * 0.4, 0.72, 0), M['white'], seg=6))
        p.append(K.sphere(0.04, (sx * 0.09, 1.38, 0.24), M['eye'], seg=6))
    p.append(K.sphere(0.06, (0, 1.32, 0.27), M['rose'] if 'rose' in M else M['red'], seg=6))
    for k in range(3):
        p.append(K.cyl(0.05, 0.02, (0, 0.65 + k * 0.18, 0.34), M['gold'], seg=6, axis='z', col=None))
    # wind-up key
    p.append(K.cyl(0.04, 0.3, (0, 0.85, -0.45), M['brass'], seg=6, axis='z', col=None))
    for sx in (-1, 1):
        p.append(K.torus(0.12, 0.035, (sx * 0.14, 0.85, -0.6), M['brass'], seg=10, seg2=4, axis='z'))
    return place(p, (0, -200, 20), 0, dyn='EN_soldier')


def horse(M, k):
    """Carousel horse on its brass pole (dyn): pole from the saddle down to the floor and up to the canopy."""
    cols = [M['white'], M['blossom'], M['gold'], M['blue']]
    body = cols[k % 4]
    P = [('s', (0, 1.2, 0), (0.42, 0.42, 0.95)), ('t', [(0, 1.4, 0.7), (0, 1.9, 1.05), (0, 2.25, 1.2)], 0.26), ('s', (0, 2.25, 1.45), (0.2, 0.22, 0.42), (0.35, 0, 0)),
         ('t', [(0.2, 0.95, 0.65), (0.22, 0.55, 1.05), (0.2, 0.35, 0.85)], 0.1), ('t', [(-0.2, 0.95, 0.65), (-0.22, 0.6, 1.0), (-0.2, 0.7, 1.35)], 0.1),
         ('t', [(0.2, 0.95, -0.65), (0.22, 0.5, -1.0), (0.2, 0.1, -1.1)], 0.1), ('t', [(-0.2, 0.95, -0.65), (-0.22, 0.45, -0.85), (-0.2, 0.1, -0.7)], 0.1)]
    p = [blob(P, body, voxel=0.045, smooth=4, ratio=0.5)]
    for k2 in range(6):
        p.append(K.tube([(0, 2.45 - k2 * 0.15, 1.25 - k2 * 0.12), (0, 2.6 - k2 * 0.12, 1.0 - k2 * 0.15)], 0.08, M['gold'], seg=6))
    p.append(K.tube([(0, 1.3, -0.95), (0, 0.9, -1.3), (0, 0.5, -1.25)], 0.1, M['gold'], seg=6))
    p.append(K.lathe([(0.0, 0), (0.5, 0.05), (0.55, 0.15), (0.0, 0.2)], (0, 1.6, -0.05), M['red'], seg=12, col=None))
    p.append(K.box((1.0, 0.06, 0.9), (0, 1.55, -0.05), M['red'], bevel=0.02, col=None))
    for sx in (-1, 1):
        p.append(K.sphere(0.06, (sx * 0.16, 2.35, 1.6), M['eye'], seg=6))
        p.append(K.tube([(sx * 0.45, 1.5, -0.05), (sx * 0.5, 1.0, 0.0)], 0.03, M['gold'], seg=4))
    p.append(K.tube([(0, 2.1, 1.7), (0.25, 1.9, 1.1), (0, 1.6, 0.4)], 0.025, M['gold'], seg=4))
    # pole: twisted brass from the floor to the canopy
    p.append(K.cyl(0.09, 9.4, (0, -0.9, 0.0), M['brass'], seg=8, col=None))
    p.append(K.sphere(0.16, (0, 2.0, 0.0), M['brass'], seg=8))
    return p


def area_A(M):
    K.slab((-26, -2, -48), (26, 0, 38), M['pave'], bevel=0.05)
    for sx in (-1, 1):
        K.slab((sx * 14 - 0.01 if sx > 0 else -22, 0, -30) if sx > 0 else (-22, 0, -30), (22, 0.3, 36) if sx > 0 else (-14, 0.3, 36), M['walk'], bevel=0.05)
        K.slab((sx * 14 - 0.25, 0, -30), (sx * 14 + 0.25, 0.32, 36), M['trim'], bevel=0.08, col=None)
    # tram rails
    for x in (-3.4, -1.9, 1.9, 3.4):
        K.box((0.25, 0.06, 66), (x, 0.03, 3), M['rail'], bevel=0.0, col=None)
    # the facades
    rows = [(-1, M['cream'], 'KONDITOREI', 30), (-1, M['rose'], 'SOUVENIRS', 26), (-1, M['sage'], 'KAFFEEHAUS', 28), (-1, M['ochre'], 'HUTMACHER', 32), (-1, M['cream'], 'BONBONS', 27),
            (1, M['ochre'], 'BÄCKEREI', 28), (1, M['cream'], 'FOTO-ATELIER', 31), (1, M['rose'], 'SPIELWAREN', 26), (1, M['sage'], 'BLUMEN', 29), (1, M['cream'], 'EIS-SALON', 30)]
    for i, (side, wall, shop, h) in enumerate(rows):
        k = i % 5
        z1 = 36 - k * 13.2
        facade(M, side * 22, z1, z1 - 13.2, h, side, wall, shop, i)
    K.col_box((-30, 0, -48), (-22, 40, 38), cam=0)
    K.col_box((22, 0, -48), (30, 40, 38), cam=0)
    # behind the spawn: the park's grand entrance arch (backdrop)
    K.slab((-22, 0, 36), (22, 34, 38.5), M['cream'], bevel=0.1)
    K.slab((-8, 0, 35.6), (8, 14, 36.1), M['window'], bevel=0.0, col=None)
    K.slab((-9, 14, 35.4), (9, 15.2, 36.2), M['trim'], bevel=0.15, col=None)
    K.text('THRILL SEEKERS', (0, 21, 35.8), 3.0, M['gold'], depth=0.3)
    K.text('· EST. FOR US ·', (0, 17.6, 35.8), 1.2, M['gold'], depth=0.2)
    for sx in (-12, 12):
        K.lathe([(1.4, 0), (1.4, 1.0), (1.1, 1.3), (1.0, 18), (1.4, 18.6), (1.4, 19.4)], (sx, 0, 35.6), M['trim'], seg=14, col=None)
        K.lathe([(1.6, 0), (0.9, 1.6), (0.2, 4.0), (0, 4.4)], (sx, 19.4, 35.6), M['slate'], seg=14, col=None)
    # gas lamps, benches, flower tubs, the advertising column
    for z in (28, 12, -4, -20):
        for sx in (-16.5, 16.5):
            lamp_post((sx, 0.3, z), 9, M['iron'], M['glow'], M['glass'])
    for (x, z) in ((-15.5, 4), (15.5, 20), (-15.5, -12), (15.5, -12)):
        K.lathe([(0.8, 0), (1.1, 1.1), (1.2, 1.2), (0, 1.2)], (x, 0.3, z), M['trim'], seg=12)
        for j in range(6):
            a = j * TAU / 6
            K.sphere(0.32, (x + math.cos(a) * 0.6, 1.7, z + math.sin(a) * 0.6), M['blossom'] if j % 2 else M['red'], seg=6)
        plant((x, 1.4, z), 6, 0.9, 0.25, M['leaf'], seed=int(x * z) & 255, pitch=(0.4, 1.0))
    litfass(M, (-12, 0, 12))
    K.marker('photo1', (-12, 5.6, 12))
    litfass(M, (12, 0, -6))

    # ---------------- the carousel at (0, 0, -24): r 12
    cx, cz = 0, -24
    K.lathe([(12.6, 0), (12.6, 0.6), (12.2, 0.7), (12.2, 1.2), (0, 1.2)], (cx, 0, cz), M['trim'], seg=36, col=None)
    fl = [K.lathe([(11.8, 0), (11.8, 0.12), (0, 0.12)], (0, 0, 0), M['wood'], seg=36, col=None)]
    for k in range(18):
        a = k * TAU / 18
        fl.append(K.box((0.1, 0.03, 11.6), (math.sin(a) * 5.8, 0.13, math.cos(a) * 5.8), M['dark_wood'], bevel=0.0, col=None, yaw=a))
    place(fl, (cx, 1.2, cz), 0, dyn='CAR_FLOOR')
    # steps up to the platform (front)
    for k in range(3):
        K.slab((-3, 0, cz + 12.6 + 0.8 * (2 - k)), (3, 0.4 * (k + 1), cz + 12.6 + 0.8 * (3 - k)), M['trim'], bevel=0.05)
    # central drum with mirrors and paintings, a ledge ring at 4.4, top at 7.2
    K.lathe([(3.6, 0), (3.6, 6.0), (3.9, 6.2), (3.9, 6.6), (3.5, 6.8), (3.5, 7.2), (0, 7.2)], (cx, 1.2, cz), M['blue'], seg=24, col=None)
    K.col_cyl((cx, 1.2, cz), 3.6, 6.0)
    K.lathe([(4.9, 0), (4.9, 0.4), (3.5, 0.4)], (cx, 4.0, cz), M['gold'], seg=24, col=None)
    K.col_cyl((cx, 4.0, cz), 4.9, 0.4)
    for k in range(12):
        a = k * TAU / 12
        mp = K.box((0.1, 1.8, 1.4), (0, 0, 0), M['glass'] if k % 2 else M['window'], bevel=0.0, col=None)
        mp.rotation_euler = (0, 0, -a)
        mp.location = K.B((cx + math.cos(a) * 3.62, 2.6, cz + math.sin(a) * 3.62))
        apply_all(mp)
        fr = K.box((0.12, 2.1, 1.7), (0, 0, 0), M['gold'], bevel=0.04, col=None)
        fr.rotation_euler = (0, 0, -a)
        fr.location = K.B((cx + math.cos(a) * 3.59, 2.6, cz + math.sin(a) * 3.59))
        apply_all(fr)
    K.col_cyl((cx, 7.2, cz), 3.5, 0.2)
    # canopy: scalloped cone with bulbs and a crown
    K.lathe([(12.8, 0), (12.8, 1.4), (12.4, 1.6), (3.0, 5.0), (1.0, 6.0), (0.0, 6.2)], (cx, 11.2, cz), M['red'], seg=24, col=None)
    K.lathe([(12.9, 0), (12.9, 1.4)], (cx, 11.2, cz), M['gold'], seg=24, col=None, cap=False)
    for k in range(24):
        a = k * TAU / 24
        K.sphere(0.55, (cx + math.cos(a) * 12.9, 11.1, cz + math.sin(a) * 12.9), M['white'], seg=8, scale=(1, 0.35, 0.7))
        K.sphere(0.18, (cx + math.cos(a) * 13.0, 12.0, cz + math.sin(a) * 13.0), M['bulb'], seg=6)
        K.box((0.2, 5.2, 0.2), (cx + math.cos(a) * 8, 13.6, cz + math.sin(a) * 8), M['white'], bevel=0.0, col=None, yaw=-a)
    K.lathe([(0.8, 0), (0.6, 1.6), (1.0, 2.0), (0.0, 3.4)], (cx, 17.2, cz), M['gold'], seg=12, col=None)
    K.tube([(cx, 20.4, cz), (cx, 23, cz)], 0.06, M['iron'])
    K.poly_mesh([(cx, 23, cz), (cx + 2.4, 22.3, cz), (cx, 21.6, cz)], [(0, 1, 2)], M['red'])
    for k in range(12):
        a = k * TAU / 12
        K.cyl(0.16, 10, (cx + math.cos(a) * 3.0, 1.2, cz + math.sin(a) * 3.0), M['brass'], seg=6, col=None)
    K.marker('car_center', (cx, 1.2, cz))
    K.marker('lever_gate', (cx, 7.4, cz))
    # the horses (dyn): moved around the loop by the chapter
    for k in range(4):
        a = k * TAU / 4
        place(horse(M, k), (cx + math.cos(a) * 8, 1.3, cz + math.sin(a) * 8), -a, dyn=f'HORSE_{k + 1}')
    # operator booth (Eileen through the low door) with the START lever; the brake wedge (Nico)
    bx, bz = 15.5, -36
    K.slab((bx - 3, 0, bz - 3), (bx + 3, 6.5, bz - 2.5), M['ochre'], bevel=0.05)
    K.slab((bx - 3, 0, bz + 2.5), (bx + 3, 6.5, bz + 3), M['ochre'], bevel=0.05)
    K.slab((bx + 2.5, 0, bz - 3), (bx + 3, 6.5, bz + 3), M['ochre'], bevel=0.05)
    K.slab((bx - 3, 0, bz - 3), (bx - 2.5, 6.5, bz - 0.8), M['ochre'], bevel=0.05)
    K.slab((bx - 3, 0, bz + 0.8), (bx - 2.5, 6.5, bz + 3), M['ochre'], bevel=0.05)
    K.slab((bx - 3, 1.62, bz - 0.8), (bx - 2.5, 6.5, bz + 0.8), M['ochre'], bevel=0.02)
    K.slab((bx - 3.4, 6.5, bz - 3.4), (bx + 3.4, 7.0, bz + 3.4), M['red'], bevel=0.1)
    K.lathe([(4.6, 0), (0, 2.0)], (bx, 7.0, bz), M['red'], seg=4, col=None)
    sign_board((bx - 3.1, 4.4, bz), 3.6, 1.0, 'OPERATOR', -math.pi / 2, M['dark_wood'], M['gold'], size=0.45, depth=0.12)
    K.slab((bx - 3.05, 2.4, bz - 2.2), (bx - 2.95, 4.0, bz - 1.2), M['window'], bevel=0.0, col=None)
    K.box((1.2, 1.4, 0.8), (bx + 1.4, 0.7, bz), M['iron'], bevel=0.1)
    lv = [K.box((0.3, 0.3, 0.3), (0, 0, 0), M['iron'], bevel=0.06, col=None), K.cyl(0.08, 1.0, (0, 0, 0), M['brass'], seg=8, col=None), K.sphere(0.18, (0, 1.0, 0), M['red'], seg=8)]
    place(lv, (bx + 1.4, 1.5, bz), 0, dyn='LV_start')
    K.marker('lever_start', (bx + 1.4, 0, bz))
    wd = [K.extrude([(-0.9, 0), (0.9, 0), (0.9, 0.0)], 0, 1, M['wood']) if False else None]
    wedge = K.poly_mesh([(-1.2, 0, 0.9), (1.2, 0, 0.9), (1.2, 1.3, 0.9), (-1.2, 1.3, 0.9), (-1.2, 0, -0.9), (1.2, 0, -0.9)],
                        [(0, 1, 2, 3), (4, 0, 3), (5, 2, 1), (4, 5, 1, 0), (3, 2, 5, 4)], M['timber'])
    K._statics.remove(wedge)
    wp = [wedge, K.box((2.6, 0.3, 0.3), (0, 0.7, 0.95), M['iron'], bevel=0.05, col=None), K.text('BRAKE', (0, 0.7, 1.12), 0.3, M['white'], depth=0.02)]
    place(wp, (cx + 5, 0, cz + 13.6), 0, dyn='BRK_brake')
    K.marker('cp_A', (0, 0.1, 26))
    K.marker('spawn_nico', (-1.5, 0.1, 28), math.pi)
    K.marker('spawn_eileen', (1.5, 0.1, 28), math.pi)
    K.marker('cp_A2', (0, 0.1, -8))
    # the moon-gate wall to the temple garden (z -48)
    K.slab((-26, 0, -50.5), (-4.5, 10, -48), M['plaster'], bevel=0.05)
    K.slab((4.5, 0, -50.5), (26, 10, -48), M['plaster'], bevel=0.05)
    K.slab((-4.5, 8.6, -50.5), (4.5, 10, -48), M['plaster'], bevel=0.05)
    K.slab((-26.5, 10, -51), (26.5, 10.6, -47.5), M['tile_roof'], bevel=0.1, col=None)
    K.lathe([(0.0, 0), (1.9, 0), (0.0, 1.4)], (0, 10.6, -49.25), M['tile_roof'], seg=4, col=None)
    K.torus(4.4, 0.35, (0, 4.4, -47.9), M['red'], seg=24, seg2=6, axis='z')
    gp = [K.cyl(4.1, 0.5, (0, 0, 0), M['red'], seg=24, axis='z', col=None)]
    for k in range(5):
        gp.append(K.box((0.2, 7.6, 0.6), (-2.4 + k * 1.2, 0, 0.1), M['gold'], bevel=0.04, col=None))
    gp.append(K.torus(1.2, 0.14, (0, 0, 0.32), M['gold'], seg=16, seg2=4, axis='z'))
    place(gp, (0, 4.4, -49.25), 0, dyn='MOON_GATE')
    K.col_box((-26, 0, -52), (-22, 30, -46), cam=0)


# ====================================================================== AREA B: temple garden
def lantern_spirit(M):
    """Paper-lantern spirit enemy (~1.3 m): a glowing paper lantern with a cheeky face and a little flame tongue."""
    p = [K.lathe([(0.0, 0.0), (0.3, 0.02), (0.52, 0.25), (0.58, 0.6), (0.52, 0.95), (0.3, 1.15), (0.0, 1.17)], (0, 0.25, 0), M['lantern'], seg=16, col=None)]
    for k in range(5):
        p.append(K.torus(0.4 + 0.15 * math.sin(math.pi * (k + 1) / 6), 0.02, (0, 0.25 + (k + 1) * 0.19, 0), M['timber'], seg=16, seg2=4))
    p.append(K.lathe([(0.32, 0), (0.32, 0.12), (0, 0.12)], (0, 1.4, 0), M['black'], seg=12, col=None))
    p.append(K.lathe([(0.32, 0), (0.32, 0.12), (0, 0.12)], (0, 0.15, 0), M['black'], seg=12, col=None))
    for sx in (-1, 1):
        p.append(K.sphere(0.09, (sx * 0.18, 0.95, 0.5), M['eye'], seg=8, scale=(1, 1.3, 0.6)))
        p.append(K.sphere(0.03, (sx * 0.2, 0.99, 0.55), M['eyew'], seg=5))
    p.append(K.tube([(-0.16, 0.7, 0.53), (0, 0.6, 0.56), (0.16, 0.7, 0.53)], 0.03, M['black'], seg=4))
    p.append(K.lathe([(0.07, 0), (0.1, 0.1), (0.0, 0.35)], (0.06, 0.45, 0.5), M['flame'], seg=6, col=None))
    for k in range(4):
        p.append(K.tube([(math.cos(k) * 0.15, 0.15, math.sin(k) * 0.15), (math.cos(k) * 0.2, -0.15, math.sin(k) * 0.2)], 0.025, M['red'], seg=4))
    return place(p, (0, -200, 30), 0, dyn='EN_lantern')


def cherry(base, h, M, seed):
    rr = random.Random(seed)
    x, y, z = base
    K.tube([(x, y, z), (x + rr.uniform(-1, 1), y + h * 0.5, z + rr.uniform(-1, 1)), (x + rr.uniform(-2, 2), y + h * 0.8, z)], h * 0.05, M['bark'], seg=8)
    parts = []
    for k in range(5):
        a = rr.uniform(0, TAU)
        d = rr.uniform(1.0, 2.6) * h / 10
        parts.append(('s', (x + math.cos(a) * d, y + h * rr.uniform(0.75, 1.0), z + math.sin(a) * d), (h * 0.22, h * 0.14, h * 0.22)))
    blob(parts, M['blossom'], voxel=h * 0.04, smooth=2, ratio=0.4)
    for k in range(8):
        K.cyl(rr.uniform(0.15, 0.3), 0.02, (x + rr.uniform(-4, 4), y + 0.01, z + rr.uniform(-4, 4)), M['blossom'], seg=6, col=None)


def stone_lantern(M, base, s=1.0):
    x, y, z = base
    K.lathe([(0.9 * s, 0), (0.9 * s, 0.3 * s), (0.35 * s, 0.5 * s), (0.3 * s, 2.0 * s), (0.8 * s, 2.2 * s), (0.8 * s, 2.4 * s), (0, 2.4 * s)], base, M['rock'], seg=6)
    K.box((1.0 * s, 1.0 * s, 1.0 * s), (x, y + 2.9 * s, z), M['rock'], bevel=0.08, col=None)
    K.box((0.6 * s, 0.6 * s, 1.02 * s), (x, y + 2.9 * s, z), M['flame'], bevel=0.0, col=None)
    K.lathe([(1.2 * s, 0), (1.2 * s, 0.15 * s), (0.2 * s, 0.9 * s), (0.3 * s, 1.1 * s), (0, 1.3 * s)], (x, y + 3.4 * s, z), M['rock'], seg=4, col=None)


def pagoda(M, base, tiers=5):
    x, y, z = base
    w = 9.0
    yy = y
    for t in range(tiers):
        h = 4.6 - t * 0.3
        K.slab((x - w / 2, yy, z - w / 2), (x + w / 2, yy + h, z + w / 2), M['red'] if t else M['plaster'], bevel=0.1, col='box' if t == 0 else None)
        for sx in (-1, 1):
            for sz in (-1, 1):
                K.box((0.5, h, 0.5), (x + sx * w / 2, yy + h / 2, z + sz * w / 2), M['dark_wood'], bevel=0.05, col=None)
        rf = K.lathe([(w * 0.95, 0), (w * 0.9, 0.35), (w * 0.62, 1.6), (0, 2.0)], (x, yy + h, z), M['tile_roof'], seg=4, col=None, smooth=False)
        rf.rotation_euler = (0, 0, math.pi / 4)
        K._apply(rf)
        for k in range(4):
            a = k * math.pi / 2 + math.pi / 4
            K.tube([(x + math.cos(a) * w * 0.62, yy + h + 0.2, z + math.sin(a) * w * 0.62), (x + math.cos(a) * w * 0.85, yy + h + 0.6, z + math.sin(a) * w * 0.85), (x + math.cos(a) * w * 0.98, yy + h + 1.1, z + math.sin(a) * w * 0.98)], 0.12, M['gold'], seg=6)
            K.sphere(0.2, (x + math.cos(a) * w * 0.98, yy + h - 0.3, z + math.sin(a) * w * 0.98), M['bulb'], seg=6)
        yy += h + 1.2
        w *= 0.82
    K.lathe([(0.4, 0), (0.3, 2.0), (0.5, 2.2), (0.15, 5.0), (0, 5.6)], (x, yy + 0.6, z), M['gold'], seg=10, col=None)
    for k in range(5):
        K.torus(0.45 - k * 0.05, 0.08, (x, yy + 1.5 + k * 0.6, z), M['gold'], seg=10, seg2=4)


def gong(M, pos, color, name):
    x, y, z = pos
    for sx in (-1.7, 1.7):
        K.box((0.35, 4.6, 0.35), (x + sx, y + 2.3, z), M['dark_wood'], bevel=0.06)
    K.box((4.4, 0.4, 0.45), (x, y + 4.6, z), M['red'], bevel=0.08, col=None)
    K.lathe([(0.0, 0), (0.25, 0.2), (0.0, 0.35)], (x - 2.2, y + 4.5, z), M['gold'], seg=6, col=None)
    K.lathe([(0.0, 0), (0.25, 0.2), (0.0, 0.35)], (x + 2.2, y + 4.5, z), M['gold'], seg=6, col=None)
    g = [K.cyl(1.3, 0.18, (0, 0, 0), M['brass'], seg=24, axis='z', col=None), K.torus(1.25, 0.1, (0, 0, 0), M['gold'], seg=24, seg2=4, axis='z'),
         K.cyl(0.42, 0.24, (0, 0, 0), color, seg=16, axis='z', col=None)]
    for sx in (-0.9, 0.9):
        g.append(K.tube([(sx, 1.0, 0), (sx * 1.1, 2.4, 0)], 0.03, M['black'], seg=4))
    place(g, (x, y + 2.2, z), 0, dyn=name)
    # tassel in the gong's colour
    K.tube([(x + 1.7, y + 4.3, z + 0.25), (x + 1.75, y + 3.4, z + 0.3)], 0.06, color, seg=4)
    K.lathe([(0.0, 0), (0.18, 0.1), (0.25, 0.7), (0.0, 0.75)], (x + 1.75, y + 2.7, z + 0.3), color, seg=8, col=None)


def koi(M, name, color):
    P = [('s', (0, 0, 0), (0.9, 0.55, 2.0)), ('s', (0, 0, 1.6), (0.75, 0.48, 0.8)), ('t', [(0, 0, -1.6), (0, 0, -2.6)], 0.35)]
    p = [blob(P, color, voxel=0.08, smooth=4, ratio=0.5)]
    for sx in (-1, 1):
        p.append(K.sphere(0.12, (sx * 0.55, 0.15, 2.1), M['eye'], seg=8))
        p.append(leaf((sx * 0.8, -0.1, 0.9), 1.0, 0.4, sx * 2.2, -0.2, 0.1, color, segs=3, fold=0.0))
    tail = leaf((0, 0, -2.6), 1.4, 0.9, math.pi, 0.0, 0.0, color, segs=3, fold=0.0)
    tail.rotation_euler = (0, math.pi / 2, 0)
    apply_all(tail)
    p.append(tail)
    for k in range(4):
        p.append(K.sphere(0.4, (math.sin(k * 2) * 0.4, 0.42, 1.2 - k * 0.8), M['white'], seg=8, scale=(1, 0.3, 1.2)))
    p.append(K.tube([(-0.4, -0.1, 2.7), (-0.6, -0.2, 3.1)], 0.04, color, seg=4))
    p.append(K.tube([(0.4, -0.1, 2.7), (0.6, -0.2, 3.1)], 0.04, color, seg=4))
    return place(p, (0, -0.15, -100 if name.endswith('1') else -106), 0, dyn=name)


def arched_bridge(M, x, za, zb, top, w=4.0):
    """Red arched footbridge along z from za (south bank, y 0) to zb (y 0), peak `top`."""
    zm = (za + zb) / 2
    n = 10
    pts = []
    for k in range(n + 1):
        t = k / n
        zz = za + (zb - za) * t
        yy = top * math.sin(math.pi * t)
        pts.append((zz, yy))
    for k in range(n):
        (z0, y0), (z1, y1) = pts[k], pts[k + 1]
        K.poly_mesh([(x - w / 2, y0, z0), (x + w / 2, y0, z0), (x + w / 2, y1, z1), (x - w / 2, y1, z1)], [(3, 2, 1, 0)], M['wood'])
        K.poly_mesh([(x - w / 2, y0 - 0.4, z0), (x - w / 2, y0, z0), (x - w / 2, y1, z1), (x - w / 2, y1 - 0.4, z1)], [(0, 1, 2, 3)], M['red'])
        K.poly_mesh([(x + w / 2, y0 - 0.4, z0), (x + w / 2, y1 - 0.4, z1), (x + w / 2, y1, z1), (x + w / 2, y0, z0)], [(0, 1, 2, 3)], M['red'])
    for sx in (-1, 1):
        K.tube([(x + sx * w / 2, yy + 1.4, zz) for (zz, yy) in pts[::2]], 0.12, M['red'])
        for (zz, yy) in pts[::2]:
            K.cyl(0.12, 1.4, (x + sx * w / 2, yy, zz), M['red'], seg=6, col=None)
            K.sphere(0.18, (x + sx * w / 2, yy + 1.5, zz), M['gold'], seg=6)
        K.col_box((x + sx * w / 2 - 0.15, 0, min(za, zb)), (x + sx * w / 2 + 0.15, top + 1.5, max(za, zb)), cam=0)
    # walkable: two ramps (up, down)
    if za > zb:
        K.col_ramp((x - w / 2, 0.0, zm), (x + w / 2, top, za), axis='z', up=-1)
        K.col_ramp((x - w / 2, 0.6, zb), (x + w / 2, top, zm), axis='z', up=1)


def area_B(M):
    z0, z1 = -50.5, -122
    K.slab((-26, -2, -60), (26, 0, -48), M['gravel'], bevel=0.05)
    for sx in (-1, 1):
        K.slab((sx * 24 - (0 if sx > 0 else 2), -2, z1) if sx < 0 else (24, -2, z1), (-24, 0, -60) if sx < 0 else (26, 0, -60), M['gravel'], bevel=0.05)
    K.col_box((-32, -6, z1), (-24, 40, z0), cam=0)
    K.col_box((24, -6, z1), (32, 40, z0), cam=0)
    # side walls: white plaster with tiled caps, bamboo in front
    for sx in (-1, 1):
        K.slab((sx * 24 - (0 if sx > 0 else 1.2), 0, z1), (sx * 24 + (1.2 if sx > 0 else 0), 9, z0), M['plaster'], bevel=0.05, col=None)
        K.slab((sx * 24 - 1.6 if sx < 0 else sx * 24 - 0.4, 9, z1), (sx * 24 + 0.4 if sx < 0 else sx * 24 + 1.6, 9.5, z0), M['tile_roof'], bevel=0.05, col=None)
        rr = random.Random(sx + 5)
        for k in range(26):
            bxx = sx * rr.uniform(20.5, 23.2)
            bz = rr.uniform(z1 + 2, z0 - 2)
            hgt = rr.uniform(10, 17)
            K.cyl(0.22, hgt, (bxx, 0, bz), M['cactus'], seg=6, col=None)
            for j in range(int(hgt / 2.4)):
                K.torus(0.24, 0.05, (bxx, 1.8 + j * 2.4, bz), M['cactus'], seg=6, seg2=3)
            for j in range(3):
                leaf((bxx, hgt - j * 1.6, bz), 2.0, 0.25, rr.uniform(0, TAU), 0.2, 0.5, M['leaf'], segs=3)
    # koi pond (kill) across the middle, z -60 … -112
    K.slab((-24, -4, -112), (24, -3.6, -60), M['rock'], bevel=0.0)
    K.slab((-24, -0.45, -112), (24, -0.35, -60), M['pond'], bevel=0.0, col=None)
    K.col_box((-24, -4, -112), (24, -0.6, -60), kill=1, cam=0)
    for k in range(18):
        a = k / 18
        for (zz) in (-60.3, -111.7):
            rock((-22 + a * 44, -0.2, zz), (1.4, 0.8, 1.0), M['rock'], seed=40 + k + (0 if zz > -80 else 50), col=None, amp=0.2)
    K.slab((-24, -4, -112), (24, 0, -111.6), M['rock'], bevel=0.0, col=None)
    # lily pads + lotus
    rr = random.Random(3)
    for k in range(26):
        x, z = rr.uniform(-22, 22), rr.uniform(-110, -62)
        if abs(x) < 6:
            continue
        K.cyl(rr.uniform(0.8, 1.6), 0.06, (x, -0.38, z), M['leaf'], seg=10, col=None)
        if k % 4 == 0:
            for j in range(6):
                leaf((x, -0.3, z), 0.6, 0.3, j * TAU / 6, 0.8, 0.2, M['blossom'], segs=3)
    # island with the pagoda (top 0.6), north bridge (arched), south bridge broken (koi carry you)
    K.lathe([(10, -4), (10.5, 0.2), (10, 0.6), (0, 0.6)], (0, 0, -86), M['rock'], seg=24, col=None)
    K.col_cyl((0, -4, -86), 9.8, 4.6)
    K.lathe([(9.4, 0.6), (9.4, 0.7), (0, 0.7)], (0, 0, -86), M['gravel'], seg=24, col=None)
    pagoda(M, (0, 0.6, -86), tiers=5)
    arched_bridge(M, 0, -59.0, -76.4, 2.6)
    # gongs around the pagoda (front side) — colours: red, gold, jade, blue
    gcol = [('GONG_red', M['red'], (-7.2, 0.7, -80.5)), ('GONG_gold', M['gold'], (-3.2, 0.7, -77.2)), ('GONG_jade', M['jade'], (3.2, 0.7, -77.2)), ('GONG_blue', M['blue'], (7.2, 0.7, -80.5))]
    for (n, c, p) in gcol:
        gong(M, p, c, n)
        K.marker(n.lower(), (p[0], p[1], p[2] + 1.0))
    # the hanging scroll at the pagoda door: four coloured dots; their numbers are faint (Notice)
    sx, sy, sz = 0, 0.6 + 4.6 / 2, -81.45
    K.box((2.6, 3.6, 0.08), (sx, sy, sz), M['paper'], bevel=0.02, col=None)
    K.cyl(0.08, 3.2, (sx, sy + 1.85, sz + 0.05), M['dark_wood'], seg=6, axis='x', col=None)
    K.cyl(0.08, 3.2, (sx, sy - 1.85, sz + 0.05), M['dark_wood'], seg=6, axis='x', col=None)
    order = [('red', 3), ('gold', 1), ('jade', 4), ('blue', 2)]
    for k, (c, n) in enumerate(order):
        y = sy + 1.2 - k * 0.8
        K.cyl(0.22, 0.05, (sx - 0.5, y, sz + 0.06), M[c] if c in M else M['jade'], seg=12, axis='z', col=None)
        t = K.text(str(n), (0, 0, 0), 0.5, M['hint_glow'], depth=0.04, dyn=f'HID_gong{k}')
        t.location = K.B((sx + 0.45, y, sz + 0.1))
    K.text('四', (sx, sy + 1.65, sz + 0.06), 0.3, M['black'], depth=0.01) if False else None
    K.marker('scroll', (sx, 0.7, sz + 2.5))
    # far side: broken bridge stubs, koi platforms between, far bank gate to the west town
    K.slab((-2.2, -4, -97.2), (2.2, 0.6, -95.6), M['wood'], bevel=0.05)
    K.slab((-2.2, -4, -112), (2.2, 0.6, -108.8), M['wood'], bevel=0.05)
    for z in (-96, -109.6):
        for sx2 in (-2.1, 2.1):
            K.cyl(0.25, 4.6, (sx2, -4, z), M['red'], seg=8, col=None)
    for k in range(3):
        K.box((4.4, 0.12, 0.6), (0, 0.4, -98 - k * 0.8), M['wood'], bevel=0.02, col=None).rotation_euler = (0.3 * (k + 1), 0.2, 0)
    koi(M, 'KOI_1', M['koi_o'])
    koi(M, 'KOI_2', M['koi_w'])
    # far bank (z -112 … -122) and the town gate
    K.slab((-26, -2, z1), (26, 0.6, -112), M['gravel'], bevel=0.05)
    for sx in (-1, 1):
        cherry((sx * 14, 0, -66), 11, M, seed=sx + 2)
        cherry((sx * 16, 0.6, -117), 10, M, seed=sx + 7)
        stone_lantern(M, (sx * 5.5, 0, -56))
        stone_lantern(M, (sx * 5.5, 0.6, -116), 0.9)
    # paper lantern strings over the garden
    for k in range(3):
        zz = -56 - k * 3
        pts = [(-22, 8, zz), (-8, 6.5, zz), (8, 6.5, zz), (22, 8, zz)]
        K.tube(pts, 0.03, M['black'], seg=4)
        for j in range(9):
            t = j / 8
            x = -20 + t * 40
            K.lathe([(0.0, 0), (0.35, 0.1), (0.42, 0.45), (0.35, 0.8), (0.0, 0.9)], (x, 6.2 - 0.6 * math.sin(math.pi * t), zz), M['lantern'], seg=10, col=None)
    # rock garden with raked sand by the west wall
    K.slab((-22, 0, -58), (-12, 0.1, -52), M['gravel'], bevel=0.02, col=None)
    for k in range(6):
        K.box((9.6, 0.03, 0.12), (-17, 0.11, -57.4 + k * 0.9), M['white'], bevel=0.0, col=None)
    rock((-19, 0.6, -55), (1.4, 1.2, 1.0), M['rock'], seed=88)
    rock((-14.5, 0.5, -56), (0.9, 0.9, 0.8), M['rock'], seed=89)
    # gate out of the garden (z -122): a wooden ranch gate in a palisade (to the west town)
    K.slab((-26, 0.6, z1 - 2), (-4, 9, z1), M['plank'], bevel=0.05)
    K.slab((4, 0.6, z1 - 2), (26, 9, z1), M['plank'], bevel=0.05)
    for k in range(22):
        x = -25 + k * 2.3
        if -5 < x < 5:
            continue
        K.lathe([(0.55, 0), (0.55, 8.6), (0.0, 9.6)], (x, 0.6, z1 - 0.6), M['plank'], seg=6, col=None)
    K.slab((-5, 9, z1 - 2), (5, 10.4, z1), M['dark_wood'], bevel=0.1, col=None)
    K.text('GOLD CREEK', (0, 9.7, z1 + 0.05), 0.9, M['gold'], depth=0.1)
    tg = [K.box((8, 7.6, 0.5), (0, 3.8, 0), M['plank'], bevel=0.08, col=None)]
    for k in range(4):
        tg.append(K.box((8.2, 0.4, 0.2), (0, 1 + k * 1.9, 0.3), M['dark_wood'], bevel=0.04, col=None))
    tg.append(K.box((0.4, 8.6, 0.2), (0, 3.8, 0.32), M['dark_wood'], bevel=0.04, col=None))
    tg[-1].rotation_euler = (0, math.atan2(8, 7.6), 0)
    apply_all(tg[-1])
    place(tg, (0, 0.6, z1 - 1), 0, dyn='TOWN_GATE')
    # hidden lily path to photo 2 (Notice): from the south bank east to the little lantern island
    for k, (x, z) in enumerate(((7.5, -63.5), (10.5, -66.5), (13.5, -69.5))):
        K.cyl(1.2, 0.15, (x, -0.1, z), M['leaf'], seg=12, dyn=f'HID_lily{k + 1}', col=None)
    rock((17, -1.5, -73), (2.4, 2.1, 2.2), M['rock'], seed=95, col=None, flat=0.3, amp=0.12)
    K.col_box((15.2, -4, -74.8), (18.8, 0.3, -71.2))
    stone_lantern(M, (17.8, 0.3, -73.8), 0.6)
    K.marker('photo2', (16.4, 1.3, -72.6))
    K.marker('cp_B', (0, 0.1, -54))
    K.marker('cp_B2', (0, 0.8, -79))
    K.marker('cp_B3', (0, 0.7, -114))


# ====================================================================== AREA C: Wild-West town + saloon (escape room 1)
def cactus(M, base, h, seed=0):
    rr = random.Random(seed)
    x, y, z = base
    r = h * 0.09
    K.lathe([(r * 0.9, 0), (r, h * 0.1), (r, h * 0.9), (r * 0.7, h * 0.98), (0, h)], base, M['cactus'], seg=10)
    for k in range(rr.choice([1, 2, 2])):
        a = rr.uniform(0, TAU)
        hy = rr.uniform(0.3, 0.55) * h
        out = (x + math.cos(a) * r * 2.6, y + hy, z + math.sin(a) * r * 2.6)
        up = (out[0], y + hy + h * rr.uniform(0.25, 0.4), out[2])
        K.tube([(x, y + hy - r * 0.5, z), (x + math.cos(a) * r * 2.0, y + hy, z + math.sin(a) * r * 2.0), out, up], r * 0.65, M['cactus'], seg=8)
        K.sphere(r * 0.65, up, M['cactus'], seg=8)
    if rr.random() < 0.5:
        K.sphere(r * 0.5, (x, y + h + r * 0.2, z), M['blossom'], seg=6)


def western_house(M, x0, x1, z0, z1, h, sign, face, wall=None, porch=True):
    """False-front western building. face = +1: front at x1 (east), -1: front at x0 (west)."""
    wall = wall or M['plank']
    K.slab((x0, 0, z0), (x1, h, z1), wall, bevel=0.05)
    fx = x1 if face > 0 else x0
    zc = (z0 + z1) / 2
    w = abs(z1 - z0)
    # tall false front with a stepped top
    K.slab((fx - 0.4, 0, z0 - 0.3), (fx + 0.4, h + 3, z1 + 0.3), wall, bevel=0.05, col=None)
    K.slab((fx - 0.5, h + 3, zc - w * 0.3), (fx + 0.5, h + 4.2, zc + w * 0.3), wall, bevel=0.05, col=None)
    sign_board((fx + face * 0.6, h + 1.4, zc), w * 0.8, 1.8, sign, face * math.pi / 2, M['dark_wood'], M['paper'], size=1.0, depth=0.2)
    for k in range(2):
        wz = zc - w * 0.25 + k * w * 0.5
        K.slab((fx + face * 0.45 - 0.05, h * 0.55, wz - 1.2), (fx + face * 0.45 + 0.05, h * 0.55 + 2.6, wz + 1.2), M['window'], bevel=0.0, col=None)
        K.slab((fx + face * 0.5 - 0.1, h * 0.55 - 0.3, wz - 1.4), (fx + face * 0.5 + 0.1, h * 0.55, wz + 1.4), M['white'], bevel=0.02, col=None)
    if porch:
        px = fx + face * 3.2
        K.slab((min(fx, px), 0, z0), (max(fx, px), 0.5, z1), M['plank'], bevel=0.05)
        K.slab((min(fx, px) - 0.2, 5.6, z0 - 0.2), (max(fx, px) + 0.2, 6.0, z1 + 0.2), M['dark_wood'], bevel=0.05, col=None)
        for zz in (z0 + 0.3, zc, z1 - 0.3):
            K.cyl(0.2, 5.1, (px - face * 0.3, 0.5, zz), M['dark_wood'], seg=8, col=None)
        K.tube([(px - face * 0.3, 1.6, z0 + 0.3), (px - face * 0.3, 1.6, z1 - 0.3)], 0.08, M['dark_wood'], seg=4)


def area_C(M):
    z0, z1 = -124, -200
    K.slab((-28, -2, z1), (28, 0.6, -122), M['dirt'], bevel=0.05)
    K.col_box((-40, 0, z1), (-32, 40, z0), cam=0)
    K.col_box((-32, 0, z1), (-26, 40, -158.2), cam=0)
    K.col_box((-32, 0, -147.8), (-26, 40, z0), cam=0)
    K.col_box((26, 0, z1), (34, 40, z0), cam=0)
    K.slab((-32, -2, -158.2), (-28, 0.6, -147.8), M['dirt'], bevel=0.02)
    # wagon ruts, hay, barrels, a water trough
    for x in (-2.0, 2.0):
        K.box((0.5, 0.04, 74), (x, 0.62, (z0 + z1) / 2), M['sand'], bevel=0.0, col=None)
    for (x, z) in ((-6, -130), (6.5, -172), (-5.5, -186), (8, -134)):
        K.lathe([(0.9, 0), (1.05, 0.7), (1.05, 1.1), (0.9, 1.8), (0, 1.8)], (x, 0.6, z), M['plank'], seg=12)
        for hh in (0.25, 1.55):
            K.torus(0.95, 0.05, (x, 0.6 + hh, z), M['iron'], seg=12, seg2=4)
    # ---- the saloon (escape room 1): x -26 … -8, z -166 … -140, swing doors on the east side
    sx0, sx1, sz0, sz1 = -26, -8, -166, -140
    Y = 0.6
    H = 10
    K.slab((sx0, Y, sz0), (sx0 + 0.6, Y + H, -152), M['plank'], bevel=0.05)
    K.slab((sx0, Y, -148.4), (sx0 + 0.6, Y + H, sz1), M['plank'], bevel=0.05)
    K.slab((sx0, Y + 6.6, -152), (sx0 + 0.6, Y + H, -148.4), M['plank'], bevel=0.05)
    K.slab((sx0, Y, sz0), (sx1, Y + H, sz0 + 0.6), M['plank'], bevel=0.05)
    K.slab((sx0, Y, sz1 - 0.6), (sx1, Y + H, sz1), M['plank'], bevel=0.05)
    K.slab((sx1 - 0.6, Y, sz0), (sx1, Y + H, -156), M['plank'], bevel=0.05)
    K.slab((sx1 - 0.6, Y, -150), (sx1, Y + H, sz1), M['plank'], bevel=0.05)
    K.slab((sx1 - 0.6, Y + 6, -156), (sx1, Y + H, -150), M['plank'], bevel=0.05)
    K.slab((sx0 - 0.4, Y + H, sz0 - 0.4), (sx1 + 0.4, Y + H + 0.6, sz1 + 0.4), M['dark_wood'], bevel=0.05)
    # false front + sign + porch
    K.slab((sx1 - 0.2, Y, sz0 - 0.4), (sx1 + 0.4, Y + H + 5, sz1 + 0.4), M['plank'], bevel=0.05, col=None)
    K.slab((sx1 - 0.2, Y + 6, -156), (sx1 + 0.4, Y + H + 5, -150), M['plank'], bevel=0.05, col=None) if False else None
    sign_board((sx1 + 0.6, Y + H + 2.4, -153), 14, 2.6, 'GOLDEN SPUR SALOON', math.pi / 2, M['dark_wood'], M['gold'], size=1.2, depth=0.25)
    K.slab((sx1, 0.6, sz0), (sx1 + 3.4, 0.95, sz1), M['plank'], bevel=0.05)
    K.slab((sx1 - 0.2, 6.6, sz0 - 0.2), (sx1 + 3.6, 7.0, sz1 + 0.2), M['dark_wood'], bevel=0.05, col=None)
    for zz in (sz0 + 0.3, -156.3, -149.7, sz1 - 0.3):
        K.cyl(0.2, 5.5, (sx1 + 3.1, 1.1, zz), M['dark_wood'], seg=8, col=None)
    # the batwing doors (decor, open)
    for s in (-1, 1):
        dw = K.box((0.15, 2.8, 2.6), (sx1 + 0.3 + s * 0, Y + 2.8, -153 + s * 1.6), M['plank'], bevel=0.05, col=None)
    # interior: floor, bar, shelf with 6 bottles, the stopped clock (2 o'clock), the mirror with a hidden 8
    K.slab((sx0 + 0.6, Y, sz0 + 0.6), (sx1 - 0.6, Y + 0.1, sz1 - 0.6), M['wood'], bevel=0.0, col=None)
    K.slab((sx0 + 2, Y, sz0 + 2.0), (sx0 + 12, Y + 3.0, sz0 + 3.4), M['dark_wood'], bevel=0.1)
    K.slab((sx0 + 1.8, Y + 3.0, sz0 + 1.8), (sx0 + 12.2, Y + 3.3, sz0 + 3.6), M['wood'], bevel=0.05, col=None)
    K.tube([(sx0 + 2, Y + 0.4, sz0 + 3.6), (sx0 + 12, Y + 0.4, sz0 + 3.6)], 0.08, M['brass'])
    # back shelf + bottles (count: 6)
    K.slab((sx0 + 2, Y + 4.2, sz0 + 0.6), (sx0 + 12, Y + 4.5, sz0 + 1.6), M['dark_wood'], bevel=0.05, col=None)
    bcols = [M['bottle_g'], M['bottle_b'], M['bottle_g'], M['bottle_a'], M['bottle_b'], M['bottle_a']]
    for k in range(6):
        bxx = sx0 + 3 + k * 1.5
        K.lathe([(0.32, 0), (0.34, 0.9), (0.14, 1.3), (0.12, 1.7), (0.15, 1.75), (0, 1.75)], (bxx, Y + 4.5, sz0 + 1.1), bcols[k], seg=10, col=None)
    # mirror (hidden 8 in soap) + clock
    K.slab((sx0 + 3.5, Y + 5.2, sz0 + 0.62), (sx0 + 10.5, Y + 8.6, sz0 + 0.7), M['mirror'], bevel=0.0, col=None)
    K.slab((sx0 + 3.3, Y + 5.0, sz0 + 0.6), (sx0 + 10.7, Y + 8.8, sz0 + 0.65), M['gold'], bevel=0.05, col=None)
    t = K.text('8', (0, 0, 0), 2.2, M['hint_glow'], depth=0.05, dyn='HID_mirror')
    t.location = K.B((sx0 + 8.6, Y + 6.9, sz0 + 0.8))
    cxk, cyk = sx0 + 15, Y + 7.0
    K.cyl(1.2, 0.3, (cxk, cyk, sz0 + 0.75), M['dark_wood'], seg=20, axis='z', col=None)
    K.cyl(1.0, 0.32, (cxk, cyk, sz0 + 0.77), M['paper'], seg=20, axis='z', col=None)
    for k in range(12):
        a = k * TAU / 12
        K.box((0.06, 0.18, 0.04), (cxk + math.sin(a) * 0.82, cyk + math.cos(a) * 0.82, sz0 + 0.95), M['black'], bevel=0.0, col=None)
    hh = K.box((0.1, 0.5, 0.04), (0, 0.25, 0), M['black'], bevel=0.0, col=None)  # hour hand at 2
    hh.rotation_euler = (0, math.radians(60), 0)
    hh.location = K.B((cxk, cyk, sz0 + 0.98))
    apply_all(hh)
    mh = K.box((0.07, 0.78, 0.04), (0, 0.39, 0), M['black'], bevel=0.0, col=None)
    mh.location = K.B((cxk, cyk, sz0 + 1.0))
    apply_all(mh)
    K.box((0.6, 2.2, 0.3), (cxk, cyk - 2.1, sz0 + 0.75), M['dark_wood'], bevel=0.05, col=None)
    # bartender's note on the bar
    K.box((1.6, 0.04, 1.1), (sx0 + 7, Y + 3.32, sz0 + 2.7), M['paper'], bevel=0.0, col=None, yaw=0.2)
    K.text('BACK ROOM:', (sx0 + 7, Y + 3.36, sz0 + 2.45), 0.16, M['black'], depth=0.01, upright=False, yaw=0.2)
    K.text('bottles · clock · mirror', (sx0 + 7, Y + 3.36, sz0 + 2.8), 0.12, M['black'], depth=0.01, upright=False, yaw=0.2)
    K.marker('note', (sx0 + 7, Y, sz0 + 5))
    # tables, chairs, cards, piano, chandelier
    for (tx, tz) in ((-18, -148), (-13, -158), (-21, -158)):
        K.lathe([(1.6, 0), (1.6, 0.12), (0.2, 0.15), (0.2, 2.2), (1.6, 2.25), (1.6, 2.4), (0, 2.4)], (tx, Y, tz), M['dark_wood'], seg=14)
        for k in range(3):
            a = k * TAU / 3 + 0.4
            K.box((1.0, 0.04, 1.4), (tx + math.cos(a) * 0.6, Y + 2.42, tz + math.sin(a) * 0.6), M['white'], bevel=0.0, col=None, yaw=a)
        for k in range(2):
            a = k * math.pi + 0.8
            cx2, cz2 = tx + math.cos(a) * 2.4, tz + math.sin(a) * 2.4
            K.box((1.2, 0.2, 1.2), (cx2, Y + 1.5, cz2), M['wood'], bevel=0.05)
            K.box((1.2, 1.8, 0.2), (cx2, Y + 2.4, cz2 + 0.55), M['wood'], bevel=0.05, col=None)
            for (lx, lz) in ((-0.5, -0.5), (0.5, -0.5), (-0.5, 0.5), (0.5, 0.5)):
                K.box((0.15, 1.4, 0.15), (cx2 + lx, Y + 0.7, cz2 + lz), M['wood'], bevel=0.0, col=None)
    K.slab((sx0 + 0.8, Y, sz1 - 4), (sx0 + 6.8, Y + 4.0, sz1 - 1.0), M['dark_wood'], bevel=0.1)
    K.slab((sx0 + 1.0, Y + 2.6, sz1 - 4.3), (sx0 + 6.6, Y + 2.8, sz1 - 3.9), M['white'], bevel=0.0, col=None)
    for k in range(14):
        K.box((0.2, 0.08, 0.3), (sx0 + 1.3 + k * 0.38, Y + 2.85, sz1 - 4.1), M['black'], bevel=0.0, col=None)
    K.tube([((sx0 + sx1) / 2, Y + H, -153), ((sx0 + sx1) / 2, Y + H - 2.4, -153)], 0.05, M['iron'], seg=4)
    K.torus(1.6, 0.12, ((sx0 + sx1) / 2, Y + H - 2.4, -153), M['iron'], seg=16, seg2=4)
    for k in range(6):
        a = k * TAU / 6
        K.lathe([(0.1, 0), (0.1, 0.4), (0, 0.45)], ((sx0 + sx1) / 2 + math.cos(a) * 1.6, Y + H - 2.3, -153 + math.sin(a) * 1.6), M['candle'], seg=6, col=None)
        K.sphere(0.09, ((sx0 + sx1) / 2 + math.cos(a) * 1.6, Y + H - 1.75, -153 + math.sin(a) * 1.6), M['flame'], seg=5)
    # back room door (dyn) in the west wall + the code lock
    K.slab((sx0 - 6, Y, -158.2), (sx0, Y + H, -157.6), M['plank'], bevel=0.05)
    K.slab((sx0 - 6, Y, -148.4), (sx0, Y + H, -147.8), M['plank'], bevel=0.05)
    K.slab((sx0 - 6.4, Y + H, -158.6), (sx0, Y + H + 0.5, -147.4), M['dark_wood'], bevel=0.05)
    br = [K.box((0.3, 6.0, 3.2), (0, 3.0, 0), M['dark_wood'], bevel=0.06, col=None), K.cyl(0.2, 0.3, (0.25, 3.0, 1.2), M['brass'], seg=8, axis='x', col=None)]
    for k in range(3):
        br.append(K.box((0.1, 0.3, 3.0), (0.2, 1 + k * 2, 0), M['iron'], bevel=0.0, col=None))
    place(br, (sx0 + 0.3, Y, -150.2), 0, dyn='DOOR_back')
    K.marker('lock_back', (sx0 + 1.8, Y, -152.4))
    K.box((0.3, 1.2, 0.8), (sx0 + 0.75, Y + 3.0, -152.4), M['iron'], bevel=0.08, col=None)
    # the back room (x -32 … -26): the mine-gate lever, a safe, dynamite crates
    K.slab((-31.6, Y, -157.6), (-26, Y + 0.1, -148.4), M['wood'], bevel=0.0, col=None)
    K.box((1.0, 2.6, 1.4), (-30.6, Y + 1.3, -153), M['iron'], bevel=0.1)
    lv = [K.box((0.3, 0.3, 0.3), (0, 0, 0), M['iron'], bevel=0.06, col=None), K.cyl(0.08, 1.3, (0, 0, 0), M['iron'], seg=8, col=None), K.sphere(0.2, (0, 1.3, 0), M['red'], seg=8)]
    place(lv, (-30.6, Y + 2.6, -153), 0, dyn='LV_mine')
    K.marker('lever_mine', (-29.6, Y, -153))
    sign_board((-31.5, Y + 6, -153), 3.6, 1.0, 'MINE GATE', math.pi / 2, M['paper'], M['red'], size=0.4, depth=0.1)
    K.col_box((-32, Y, -158.2), (-31.4, Y + H, -147.8))
    # other buildings
    western_house(M, 8, 26, -150, -128, 9, 'GENERAL STORE', -1, M['plank'])
    western_house(M, 8, 26, -176, -156, 8, 'SHERIFF', -1, M['adobe'])
    # water tower
    for (lx, lz) in ((15, -183), (21, -183), (15, -189), (21, -189)):
        K.box((0.6, 12, 0.6), (lx, 6.6, lz), M['dark_wood'], bevel=0.05)
    K.lathe([(3.6, 0), (3.6, 4.6), (3.9, 4.7), (0.0, 6.4)], (18, 12.6, -186), M['plank'], seg=16, col=None)
    for hh in (0.6, 2.2, 3.8):
        K.torus(3.62, 0.08, (18, 12.6 + hh, -186), M['iron'], seg=16, seg2=4)
    K.col_box((14.5, 0.6, -189.5), (21.5, 12.6, -182.5)) if False else None
    for k in range(6):
        cactus(M, (random.Random(k).uniform(-24, 24), 0.6, -126 - k * 13 + 3), 3 + k % 3, seed=k)
    # mine entrance at the far end (z -200): a rocky mountain with a timbered portal, boards (breakable) and a gate (dyn)
    K.slab((-28, 0.6, z1 - 4), (-4, 30, z1), M['canyon'], bevel=0.3)
    K.slab((4, 0.6, z1 - 4), (28, 30, z1), M['canyon'], bevel=0.3)
    K.slab((-4, 8, z1 - 4), (4, 30, z1), M['canyon'], bevel=0.3)
    for k in range(7):
        rock((-24 + k * 8, 18 + (k % 3) * 4, z1 - 1), (6, 8, 4), M['canyon'], seed=200 + k, col=None, amp=0.25)
    for sx in (-4.4, 4.4):
        K.box((0.9, 8, 0.9), (sx, 4.6, z1 + 0.4), M['dark_wood'], bevel=0.1, col=None)
    K.box((10, 1, 1), (0, 8.6, z1 + 0.4), M['dark_wood'], bevel=0.1, col=None)
    sign_board((0, 10.2, z1 + 0.8), 7, 1.4, 'LUCKY STRIKE MINE', 0, M['plank'], M['black'], size=0.6, depth=0.15)
    bd = []
    for k in range(5):
        b = K.box((8.6, 0.8, 0.3), (0, 0, 0), M['plank'], bevel=0.05, col=None)
        b.rotation_euler = (0, math.radians((k - 2) * 7), 0)
        b.location = K.B((0, 1.2 + k * 1.4, 0))
        apply_all(b)
        bd.append(b)
    bd.append(K.text('KEEP OUT', (0, 4.0, 0.25), 0.6, M['red'], depth=0.04))
    place(bd, (0, Y, z1 + 1.0), 0, dyn='BRK_boards')
    mg = [K.box((8, 7.4, 0.3), (0, 3.7, 0), M['iron'], bevel=0.05, col=None)]
    for k in range(9):
        mg.append(K.cyl(0.08, 7.2, (-3.6 + k * 0.9, 0.1, 0.2), M['iron'], seg=6, col=None))
    place(mg, (0, Y, z1 - 0.6), 0, dyn='GATE_mine')
    K.marker('boards', (0, Y, z1 + 2))
    K.marker('cp_C', (0, 0.7, -128))
    K.marker('cp_C2', (-5, 0.7, -153))
    K.marker('cp_C3', (0, 0.7, -194))


def outlaw_crow(M):
    """Desperado crow enemy (~1.2 m) with a tiny cowboy hat and a bandana."""
    P = [('s', (0, 0.6, 0), (0.32, 0.38, 0.42)), ('s', (0, 1.0, 0.2), (0.24, 0.24, 0.24))]
    for sx in (-1, 1):
        P.append(('s', (sx * 0.3, 0.65, -0.05), (0.08, 0.26, 0.38), (0.2, 0, sx * 0.3)))
    p = [blob(P, M['crow'], voxel=0.03, smooth=4, ratio=0.5)]
    p.append(K.cyl(0.08, 0.36, (0, 1.0, 0.55), M['gold'], seg=8, r2=0.0, axis='z', col=None))
    for sx in (-1, 1):
        p.append(K.sphere(0.06, (sx * 0.12, 1.08, 0.38), M['eyew'], seg=6))
        p.append(K.sphere(0.035, (sx * 0.13, 1.08, 0.42), M['eye'], seg=6))
        p.append(K.tube([(sx * 0.12, 0.3, 0), (sx * 0.13, 0.0, 0.05)], 0.03, M['gold'], seg=4))
    p.append(K.lathe([(0.42, 0), (0.42, 0.04), (0.2, 0.06), (0.18, 0.3), (0, 0.32)], (0, 1.2, 0.18), M['hat'], seg=12, col=None))
    p.append(K.torus(0.24, 0.07, (0, 0.82, 0.12), M['red'], seg=12, seg2=4))
    p.append(K.tube([(0, 0.5, -0.38), (0, 0.4, -0.7), (0, 0.55, -0.82)], 0.12, M['crow'], seg=6))
    return place(p, (0, -200, 40), 0, dyn='EN_crow')


# ====================================================================== AREA D: the mine (Sokoban trench, mine carts)
def area_D(M):
    z0, z1 = -204, -246
    Y = 0.6
    K.slab((-8, -2, -212.75), (8, Y, -200), M['dirt'], bevel=0.02)
    K.slab((-8, -4, -217.75), (8, Y - 2.5, -212.75), M['dirt'], bevel=0.0)
    K.slab((-8, -2, -224), (8, Y, -217.75), M['dirt'], bevel=0.02)
    K.slab((-8, -2, z1), (8, Y, -236), M['dirt'], bevel=0.02)
    K.col_box((-8, -30, -236), (8, -6, -224), kill=1, cam=0)
    # tunnel: rock walls, timber frames, lamps, ceiling
    for sx in (-1, 1):
        K.slab((sx * 8 - (0 if sx > 0 else 4), -10, z1), (sx * 8 + (4 if sx > 0 else 0), 12, z0), M['canyon'], bevel=0.1)
    K.slab((-12, 10.5, z1), (12, 12, z0), M['canyon'], bevel=0.1, col=None)
    for k in range(9):
        z = z0 - 1 - k * 5
        for sx in (-7.5, 7.5):
            K.box((0.8, 10, 0.8), (sx, Y + 5, z), M['dark_wood'], bevel=0.1, col=None)
        K.box((16, 0.8, 0.8), (0, Y + 9.8, z), M['dark_wood'], bevel=0.1, col=None)
        if k % 2 == 0:
            K.tube([(6.8, Y + 9.4, z), (6.8, Y + 8.4, z)], 0.04, M['iron'], seg=4)
            K.lathe([(0, 0), (0.3, 0.1), (0.35, 0.6), (0.2, 0.75), (0, 0.8)], (6.8, Y + 7.6, z), M['glass'], seg=8, col=None)
            K.sphere(0.18, (6.8, Y + 7.9, z), M['glow'], seg=6)
    # Sokoban: two ore crates; the 2-cell trench (z -214 … -219) needs both, in a line at x 0
    for k, (x, z) in enumerate(((0, -209.0), (-2.5, -206.5))):
        cp = [K.box((2.46, 2.46, 2.46), (0, 1.23, 0), M['plank'], bevel=0.1, col=None)]
        for sxx in (-1.24, 1.24):
            cp.append(K.box((0.1, 2.5, 0.5), (sxx, 1.23, 0), M['dark_wood'], bevel=0.0, col=None))
        cp.append(K.box((2.5, 0.5, 0.1), (0, 1.23, 1.24), M['dark_wood'], bevel=0.0, col=None))
        cp.append(K.text('ORE', (0, 1.9, 1.3), 0.45, M['black'], depth=0.02))
        for j in range(5):
            cp.append(K.sphere(0.35, (random.Random(j + k).uniform(-0.8, 0.8), 2.5, random.Random(j * 3).uniform(-0.8, 0.8)), M['gold'] if j % 2 else M['rock'], seg=6))
        place(cp, (x, Y, z), 0, dyn=f'ORE_{k + 1}')
    sign_board((-6.5, Y + 3.6, -212.5), 2.8, 1.4, 'MIND\nTHE GAP', math.pi / 2, M['paper'], M['red'], size=0.4, depth=0.1)
    K.marker('bell_ore', (5.5, Y, -207))
    K.lathe([(0.0, 0), (0.6, 0.0), (0.55, 0.2), (0.45, 0.8), (0.25, 1.1), (0, 1.2)], (6.4, Y + 4.4, -207), M['brass'], seg=12, col=None)
    K.box((0.5, 5.6, 0.5), (7.2, Y + 2.8, -207), M['dark_wood'], bevel=0.05)
    K.box((1.6, 0.4, 0.4), (6.6, Y + 5.6, -207), M['dark_wood'], bevel=0.05, col=None)
    # the chasm (z -224 … -236) with a rail line and two mine carts shuttling across
    for x in (-0.8, 0.8):
        K.box((0.2, 0.15, 24), (x, Y + 0.08, -230), M['rail'], bevel=0.0, col=None)
    for k in range(10):
        K.box((2.4, 0.2, 0.3), (0, Y - 0.1, -225 + -k * 1.2), M['dark_wood'], bevel=0.0, col=None)
    for k in range(4):
        K.box((0.6, 12, 0.6), (0, Y - 12.2, -226 - k * 3.2), M['dark_wood'], bevel=0.05, col=None)
    for k in range(2):
        cart = [K.slab((-1.4, 0, -1.6), (1.4, 1.5, 1.6), M['rust'], bevel=0.12, col=None)]
        cart.append(K.slab((-1.25, 0.25, -1.45), (1.25, 1.52, 1.45), M['black'], bevel=0.0, col=None))
        for sxx in (-1.45, 1.45):
            for szz in (-1.0, 1.0):
                cart.append(K.cyl(0.45, 0.25, (sxx, 0.0, szz), M['iron'], seg=12, axis='x', col=None))
        cart.append(K.box((2.6, 0.12, 2.9), (0, 1.0, 0), M['plank'], bevel=0.02, col=None))
        place(cart, (0, Y + 0.4, -225.6 - k * 8.8), 0, dyn=f'CART_{k + 1}')
    K.marker('cp_D', (0, Y + 0.1, -206))
    K.marker('cp_D2', (0, Y + 0.1, -221))
    # exit to the canyon (light)
    K.slab((-8, -2, z1 - 2), (8, Y, z1), M['sand'], bevel=0.02)


# ====================================================================== AREA E: desert canyon (timed steam vent)
def tumbleweed(M):
    p = []
    rr = random.Random(5)
    for k in range(14):
        a, b = rr.uniform(0, TAU), rr.uniform(-1.2, 1.2)
        p.append(K.torus(0.9, 0.04, (0, 0, 0), M['twig'], seg=12, seg2=3))
        p[-1].rotation_euler = (b, a, rr.uniform(0, 3))
        apply_all(p[-1])
    return place(p, (0, -200, 50), 0, dyn='TUMBLE')


def area_E(M):
    z0, z1 = -248, -322
    K.slab((-34, -2, z1), (34, 0.6, z0), M['sand'], bevel=0.05)
    K.col_box((-40, 0, z1), (-30, 60, z0), cam=0)
    K.col_box((30, 0, z1), (40, 60, z0), cam=0)
    # canyon walls (stacked strata)
    rr = random.Random(9)
    for sx in (-1, 1):
        for k in range(9):
            z = z0 - 4 - k * 8.5
            rock((sx * 34, 9, z), (6, 14 + rr.uniform(0, 6), 5.5), M['canyon'], seed=300 + k + sx * 20, col=None, amp=0.18)
            rock((sx * 31, 2, z + 3), (3, 2.5, 3), M['canyon'], seed=330 + k + sx * 20, col=None, amp=0.25)
    # the mesa (top 12) on the east side with the lever; the steam vent below it
    K.slab((8, 0.6, -300), (26, 12, -276), M['canyon'], bevel=0.6)
    for k in range(5):
        K.slab((8.2, 2.2 + k * 2.2, -299.8), (25.8, 2.5 + k * 2.2, -276.2), M['canyon_dark'], bevel=0.0, col=None)
    rock((17, 12.4, -288), (8, 1.2, 10), M['canyon'], seed=341, col=None, flat=0.6)
    for k in range(6):
        rock((8.2 + (k % 2) * 17.6, 4 + (k // 2) * 3, -298 + k * 4), (2.4, 4, 3), M['canyon'], seed=350 + k, col=None, amp=0.25)
        rock((10 + k * 3, 3, -300.6), (2.2, 3.2, 1.6), M['canyon_dark'], seed=360 + k, col=None, amp=0.25)
    # steam vent (fan when the pump button runs) at x 5, z -288 → lifts to the mesa
    K.lathe([(1.8, 0), (2.0, 0.6), (1.5, 0.8), (1.5, 0.4), (0, 0.4)], (4.6, 0.6, -288), M['iron'], seg=14, col=None)
    K.cyl(1.4, 0.05, (4.6, 1.15, -288), M['black'], seg=14, col=None)
    K.marker('vent', (4.6, 0.6, -288))
    # the pump (timed button) with a big wheel and pipes
    K.box((1.6, 2.2, 1.6), (-3, 1.7, -288), M['rust'], bevel=0.15)
    K.torus(1.0, 0.12, (-3, 3.4, -287.2), M['iron'], seg=16, seg2=4, axis='z')
    K.tube([(-2.2, 1.2, -288), (1, 0.8, -288), (3.2, 0.8, -288)], 0.25, M['rust'])
    K.marker('btn_steam', (-0.2, 0.6, -291))
    # mesa top: lever lowers the lift; lift (dyn) on the north face
    lv = [K.box((0.4, 0.4, 0.4), (0, 0, 0), M['iron'], bevel=0.08, col=None), K.cyl(0.1, 1.6, (0, 0, 0), M['iron'], seg=8, col=None), K.sphere(0.25, (0, 1.6, 0), M['red'], seg=8)]
    K.box((1.2, 1.2, 1.2), (12, 12.6, -278.5), M['rust'], bevel=0.1)
    place(lv, (12, 13.2, -278.5), 0, dyn='LV_lift')
    K.marker('lever_lift', (12, 12, -279.8))
    lp = [K.box((4.0, 0.4, 3.0), (0, 0, 0), M['plank'], bevel=0.05, col=None)]
    for sxx in (-1.9, 1.9):
        lp.append(K.box((0.2, 3.0, 0.2), (sxx, 1.5, -1.4), M['iron'], bevel=0.0, col=None))
        lp.append(K.tube([(sxx, 3.0, -1.4), (sxx, 14, -1.6)], 0.04, M['iron'], seg=4))
    place(lp, (14, 0.8, -273.5), 0, dyn='LIFT')
    K.box((5, 0.8, 0.8), (14, 14.6, -275.2), M['dark_wood'], bevel=0.05, col=None)
    K.torus(0.6, 0.12, (14, 12.4, -275.0), M['iron'], seg=12, seg2=4, axis='x')
    # adobe pueblo by the west wall, skulls, a cart wheel, cacti
    for k, (x, z, w, h) in enumerate(((-22, -258, 8, 6), (-22, -270, 6, 9), (-23, -284, 7, 5))):
        K.slab((x - w / 2, 0.6, z - w / 2), (x + w / 2, 0.6 + h, z + w / 2), M['adobe'], bevel=0.25)
        for j in range(4):
            K.cyl(0.2, 1.6, (x + w / 2 - 0.1, 0.6 + h - 0.6, z - w / 2 + 1 + j * 1.6), M['dark_wood'], seg=6, axis='x', col=None)
        K.slab((x + w / 2 - 0.05, 0.6, z - 0.8), (x + w / 2 + 0.05, 3.2, z + 0.8), M['black'], bevel=0.0, col=None)
    for k in range(9):
        cactus(M, (rr.uniform(-20, 4), 0.6, rr.uniform(z1 + 4, z0 - 4)), rr.uniform(4, 8), seed=50 + k)
    for k in range(3):
        x, z = rr.uniform(-15, 0), rr.uniform(-310, -255)
        sk = blob([('s', (x, 0.9, z), (0.6, 0.5, 0.8)), ('s', (x, 0.75, z + 0.7), (0.35, 0.3, 0.4))], M['bone'], voxel=0.06, smooth=3)
        for sxx in (-1, 1):
            K.tube([(x + sxx * 0.4, 1.1, z - 0.2), (x + sxx * 1.2, 1.3, z - 0.3), (x + sxx * 1.5, 1.8, z - 0.1)], 0.09, M['bone'], seg=6)
    # photo 3: on the tallest pueblo roof (only reachable from the steam column side, via a hidden plank)
    K.marker('photo3', (-22, 10.4, -270))
    K.box((1.8, 0.3, 6.2), (-21.5, 7.45, -277.6), M['plank'], bevel=0.05, dyn='HID_plank', col=None)
    for k in range(3):
        K.box((0.3, 0.9, 2.2), (-24.6, 6.1, -284 + (k - 1) * 2.0), M['dark_wood'], bevel=0.03, col=None) if False else None
    # ladders on the adobe walls (decor), little windows
    for (x, z, h) in ((-18.4, -258, 6), (-18.9, -284, 5)):
        for sxx in (-0.5, 0.5):
            K.box((0.12, h + 1.2, 0.12), (x, 0.6 + (h + 1.2) / 2, z + sxx), M['dark_wood'], bevel=0.0, col=None)
        for j in range(int(h / 0.6)):
            K.box((0.1, 0.1, 1.0), (x, 1.0 + j * 0.6, z), M['dark_wood'], bevel=0.0, col=None)
    # zipline poles from the mesa to the mansion hill
    K.box((0.6, 6, 0.6), (17, 15, -299), M['dark_wood'], bevel=0.05, col=None)
    K.marker('zip_start', (17, 15.2, -299.2))
    K.marker('cp_E', (0, 0.7, -252))
    K.marker('cp_E2', (12, 12.1, -282))
    tumbleweed(M)


# ====================================================================== AREA F: haunted mansion (escape room 2), floor 12
def ghost(M):
    p = [K.lathe([(0.0, 1.7), (0.35, 1.62), (0.52, 1.35), (0.58, 0.9), (0.62, 0.4), (0.7, 0.1), (0.0, 0.1)], (0, 0, 0), M['ghost'], seg=16, col=None)]
    for k in range(6):
        a = k * TAU / 6
        p.append(K.sphere(0.2, (math.cos(a) * 0.55, 0.12, math.sin(a) * 0.55), M['ghost'], seg=8, scale=(1, 1.4, 1)))
    for sx in (-1, 1):
        p.append(K.sphere(0.1, (sx * 0.18, 1.3, 0.48), M['black'], seg=8, scale=(1, 1.5, 0.5)))
        p.append(K.tube([(sx * 0.5, 1.0, 0), (sx * 0.85, 1.2, 0.25), (sx * 0.95, 1.45, 0.3)], 0.1, M['ghost'], seg=6))
    p.append(K.sphere(0.12, (0, 1.0, 0.5), M['black'], seg=8, scale=(1, 1.3, 0.5)))
    return place(p, (0, -200, 60), 0, dyn='EN_ghost')


def portrait(M, pos, yaw, candles, k):
    """An oil portrait (a gloomy figure) with N ghost candles in front of it (hidden, Notice)."""
    x, y, z = pos
    p = [K.box((3.2, 4.2, 0.25), (0, 0, 0), M['gold'], bevel=0.12, col=None), K.box((2.6, 3.6, 0.1), (0, 0, 0.13), M['painting'], bevel=0.0, col=None)]
    p.append(K.sphere(0.55, (0, 0.6, 0.2), M['skin'], seg=10, scale=(0.8, 1, 0.3)))
    p.append(K.lathe([(0.0, 0), (1.1, 0.0), (0.7, 1.4), (0.0, 1.5)], (0, -1.7, 0.18), M['dark_wood'] if k % 2 else M['carpet'], seg=8, col=None))
    p.append(K.sphere(0.6, (0, 1.05, 0.15), M['black'], seg=8, scale=(0.9, 0.6, 0.3)))
    place(p, pos, yaw)
    c = []
    for j in range(candles):
        cx = (j - (candles - 1) / 2) * 0.5
        c.append(K.cyl(0.1, 0.5, (cx, 0, 0), M['candle'], seg=6, col=None))
        c.append(K.lathe([(0.0, 0), (0.08, 0.05), (0.0, 0.25)], (cx, 0.5, 0), M['flame'], seg=5, col=None))
    c.append(K.box((max(0.6, candles * 0.5 + 0.2), 0.1, 0.4), (0, -0.05, 0), M['brass'], bevel=0.02, col=None))
    fx, fy, fz = rot((0, -2.6, 0.6), yaw, pos)
    place(c, (fx, fy, fz), yaw, dyn=f'HID_candles{k}')


def area_F(M):
    z0, z1 = -326, -398
    Y = 12
    # the hill up to the mansion (the zipline arrives on the porch)
    K.slab((-30, -2, z0 + 4), (30, Y, z1), M['canyon_dark'], bevel=0.3)
    K.slab((-30, Y, z0 + 4), (30, Y + 0.05, z0 - 2), M['dead_grass'], bevel=0.0, col=None)
    K.col_box((-36, 0, z1), (-28, 60, z0 + 4), cam=0)
    K.col_box((28, 0, z1), (36, 60, z0 + 4), cam=0)
    # dead trees + gravestones out front
    for k, x in enumerate((-20, -12, 14, 22)):
        K.tube([(x, Y, -328), (x + 0.6, Y + 5, -328.4), (x - 0.4, Y + 9, -328)], 0.5, M['dark_wood'], seg=8)
        for j in range(3):
            a = j * 2.1 + k
            K.tube([(x, Y + 6 + j, -328.2), (x + math.cos(a) * 3, Y + 8 + j, -328.2 + math.sin(a) * 2), (x + math.cos(a) * 4.2, Y + 9.6 + j, -328 + math.sin(a) * 2.6)], 0.18, M['dark_wood'], seg=6)
    for k in range(5):
        x = -18 + k * 9
        K.lathe([(0.0, 0), (1.0, 0), (1.0, 1.8), (0.8, 2.3), (0.0, 2.6)], (x, Y, -331.5), M['rock'], seg=4, col=None)
    # mansion shell: x -22 … 22, z -334 … -398, height 22, roofed (dark)
    mx0, mx1, mz0, mz1 = -22, 22, -334, -398
    H = 20
    K.slab((mx0, Y, mz1), (mx0 + 1, Y + H, mz0), M['damask'], bevel=0.02)
    K.slab((mx1 - 1, Y, mz1), (mx1, Y + H, -361), M['damask'], bevel=0.02)
    K.slab((mx1 - 1, Y, -355), (mx1, Y + H, mz0), M['damask'], bevel=0.02)
    K.slab((mx1 - 1, Y + 1.62, -361), (mx1, Y + H, -355), M['damask'], bevel=0.02)
    K.slab((mx0, Y, mz0 - 1), (-3, Y + H, mz0), M['damask'], bevel=0.02)
    K.slab((3, Y, mz0 - 1), (mx1, Y + H, mz0), M['damask'], bevel=0.02)
    K.slab((-3, Y + 8, mz0 - 1), (3, Y + H, mz0), M['damask'], bevel=0.02)
    K.slab((mx0 - 1, Y + H, mz1 - 1), (mx1 + 1, Y + H + 1, mz0 + 1), M['slate'], bevel=0.1)
    for k in range(3):
        K.lathe([(2.6, 0), (2.6, 6), (0, 11)], (-16 + k * 16, Y + H + 1, -366), M['slate'], seg=4, col=None)
    # gothic facade outside: dark stone, pointed windows, the open doors
    K.slab((mx0 - 0.4, Y, mz0 - 0.1), (-3, Y + H + 2, mz0 + 0.5), M['stone_dark'], bevel=0.05, col=None)
    K.slab((3, Y, mz0 - 0.1), (mx1 + 0.4, Y + H + 2, mz0 + 0.5), M['stone_dark'], bevel=0.05, col=None)
    K.slab((-3, Y + 8, mz0 - 0.1), (3, Y + H + 2, mz0 + 0.5), M['stone_dark'], bevel=0.05, col=None)
    for x in (-15, -9, 9, 15):
        for yy in (Y + 3, Y + 11):
            K.poly_mesh([(x - 1.4, yy, mz0 + 0.55), (x + 1.4, yy, mz0 + 0.55), (x + 1.4, yy + 4, mz0 + 0.55), (x, yy + 5.6, mz0 + 0.55), (x - 1.4, yy + 4, mz0 + 0.55)], [(0, 1, 2, 3, 4)], M['window_violet'])
    sign_board((0, Y + 10.5, mz0 + 0.8), 12, 2.2, 'THE GRIMWOOD MANOR', 0, M['black'], M['bone'], size=0.9, depth=0.2)
    K.marker('porch', (0, Y, -330))
    # interior: carpet runner, candelabras, cobwebs, armour, the grandfather clock
    K.slab((mx0 + 1, Y, mz1), (mx1 - 1, Y + 0.05, mz0 - 1), M['floor_wood'], bevel=0.0, col=None)
    K.slab((-3, Y + 0.05, -396), (3, Y + 0.1, mz0 - 1), M['carpet'], bevel=0.0, col=None)
    for z in (-340, -352, -364, -376):
        for sx in (-1, 1):
            x = sx * 18
            K.lathe([(0.8, 0), (0.8, 0.2), (0.2, 0.4), (0.15, 4.4), (0.6, 4.6), (0, 4.7)], (x, Y, z), M['brass'], seg=8)
            for j in range(3):
                K.cyl(0.1, 0.6, (x + (j - 1) * 0.45, Y + 4.7, z), M['candle'], seg=6, col=None)
                K.sphere(0.08, (x + (j - 1) * 0.45, Y + 5.42, z), M['flame'], seg=5)
            K.poly_mesh([(sx * 20.9, Y + 18, z), (sx * 20.9, Y + 14, z - 3), (sx * 17.5, Y + 18, z - 3)], [(0, 1, 2)], M['cobweb'])
    # ghosts patrol (template) — a grand staircase in the middle back (decor), the clock
    for k in range(8):
        K.slab((-6, Y, -387 - (k + 1) * 1.0), (6, Y + 0.625 * (k + 1), -387 - k * 1.0), M['dark_wood'], bevel=0.03, col=None)
    K.slab((-7, Y, -398), (7, Y + 5, -395), M['dark_wood'], bevel=0.0)
    K.col_ramp((-6, Y, -395), (6, Y + 5, -387), axis='z', up=-1)
    for sx in (-6.3, 6.3):
        K.tube([(sx, Y + 1.4, -387), (sx, Y + 6.4, -395)], 0.12, M['brass'])
    K.lathe([(0.8, 0), (0.8, 6.4), (0.9, 6.6), (0.6, 7.4), (0, 7.5)], (17, Y, -394), M['dark_wood'], seg=4)
    K.cyl(0.6, 0.1, (17, Y + 5.6, -393.4), M['paper'], seg=12, axis='z', col=None)
    # the candle-order puzzle: four portraits on the west wall; four floor tiles in front of them
    for k, (z, n) in enumerate(((-346, 3), (-354, 1), (-362, 4), (-370, 2))):
        portrait(M, (-20.8, Y + 7, z), math.pi / 2, n, k)
        tl = [K.box((2.4, 0.16, 2.4), (0, 0.08, 0), M['floor_tile'], bevel=0.05, col=None), K.cyl(0.6, 0.05, (0, 0.16, 0), M['brass'], seg=12, col=None)]
        place(tl, (-16, Y, z), 0, dyn=f'TILE_{k + 1}')
        K.marker(f'tile_{k + 1}', (-16, Y, z))
    # the cracked bookcase (Nico) on the east wall hides a low passage (Eileen) to the lever room
    bk = [K.box((1.0, 9, 6), (0, 4.5, 0), M['dark_wood'], bevel=0.08, col=None)]
    for j in range(4):
        bk.append(K.box((1.1, 0.25, 5.8), (0, 1.8 + j * 2.1, 0), M['dark_wood'], bevel=0.02, col=None))
        for q in range(9):
            bk.append(K.box((0.8, 1.4 + (q % 3) * 0.2, 0.45), (-0.1, 2.6 + j * 2.1, -2.4 + q * 0.6), [M['carpet'], M['jade'], M['blue'], M['paper']][q % 4], bevel=0.02, col=None))
    place(bk, (20.4, Y, -358), 0, dyn='BRK_bookcase')
    K.slab((21, Y, -361.5), (28, Y + 1.62, -360.2), M['stone_dark'], bevel=0.0, col=None) if False else None
    # passage behind (x 21 … 27, z -360.8 … -355.2), roof at 1.62 → lever room
    K.slab((21, Y - 0.2, -361), (27, Y, -355), M['floor_wood'], bevel=0.0)
    K.slab((21, Y + 1.62, -361), (27, Y + 3, -355), M['stone_dark'], bevel=0.0)
    K.slab((21, Y, -362), (27, Y + 3, -361), M['stone_dark'], bevel=0.0)
    K.slab((21, Y, -355), (27, Y + 3, -354), M['stone_dark'], bevel=0.0)
    K.slab((27, Y, -366), (33, Y + 6, -350), M['stone_dark'], bevel=0.0)
    K.slab((21, Y - 0.2, -366), (27, Y, -350), M['floor_wood'], bevel=0.0, col=None)
    K.slab((22, Y - 0.2, -362), (27, Y + 0.0, -361), M['floor_wood'], bevel=0.0, col=None) if False else None
    lv = [K.box((0.4, 0.4, 0.4), (0, 0, 0), M['iron'], bevel=0.08, col=None), K.cyl(0.08, 1.2, (0, 0, 0), M['iron'], seg=8, col=None), K.sphere(0.2, (0, 1.2, 0), M['red'], seg=8)]
    place(lv, (26.0, Y + 0.2, -358), 0, dyn='LV_ride')
    K.marker('lever_ride', (25.6, Y, -358))
    K.sphere(0.25, (26.5, Y + 1.2, -356), M['flame'], seg=6)
    # back exit door (dyn) behind the staircase landing → the coaster station
    K.slab((mx0, Y, mz1 - 1), (-3, Y + H, mz1), M['damask'], bevel=0.02)
    K.slab((3, Y, mz1 - 1), (mx1, Y + H, mz1), M['damask'], bevel=0.02)
    K.slab((-3, Y, mz1 - 1), (3, Y + 5, mz1), M['damask'], bevel=0.02)
    K.slab((-3, Y + 12.4, mz1 - 1), (3, Y + H, mz1), M['damask'], bevel=0.02)
    ex = [K.box((6, 7, 0.5), (0, 3.5, 0), M['dark_wood'], bevel=0.08, col=None), K.text('RIDE EXIT', (0, 5.6, 0.3), 0.5, M['bone'], depth=0.03)]
    place(ex, (0, Y + 5, mz1 - 0.5), 0, dyn='DOOR_exit')
    K.marker('cp_F', (0, Y + 0.1, -330))
    K.marker('cp_F2', (0, Y + 0.1, -342))


# ====================================================================== AREA G: rollercoaster (climax), floor 12
def area_G(M):
    Y = 12
    z0, z1 = -398, -492
    # station platform beyond the exit (on top of the staircase landing, Y+5)
    K.slab((-10, Y, -410), (10, Y + 5, z0), M['plank'], bevel=0.1)
    K.slab((-10.2, Y + 5, -410.2), (10.2, Y + 5.2, z0 + 0.2), M['dark_wood'], bevel=0.05, col=None)
    K.slab((-10.5, Y + 12, -410.5), (10.5, Y + 12.6, z0 + 0.5), M['red'], bevel=0.1, col=None)
    for (x, z) in ((-9.6, -400), (9.6, -400), (-9.6, -409.6), (9.6, -409.6)):
        K.cyl(0.3, 7, (x, Y + 5, z), M['dark_wood'], seg=8, col=None)
    sign_board((0, Y + 13.8, z0 - 0.2), 10, 2.0, 'THE COMET', 0, M['red'], M['gold'], size=1.2, depth=0.2)
    # ground far below (kill) and the lattice towers
    K.slab((-40, -6, z1 - 10), (40, -5, -410), M['dead_grass'], bevel=0.0)
    K.col_box((-40, -6, z1 - 10), (40, 0, -410), kill=1, cam=0)
    K.col_box((-46, -6, z1 - 10), (-36, 80, z0), cam=0)
    K.col_box((36, -6, z1 - 10), (46, 80, z0), cam=0)
    # the track: a path of points (game coords) with walkable straight pieces; built from ties + two rails
    path = [(0, Y + 5.5, -412), (0, Y + 6.5, -420), (0, Y + 14, -430), (0, Y + 22, -440), (0, Y + 30, -450), (2, Y + 32, -458),
            (8, Y + 30, -466), (16, Y + 20, -470), (24, Y + 14, -466), (28, Y + 14, -456), (24, Y + 16, -446), (14, Y + 18, -440), (6, Y + 22, -446), (2, Y + 26, -456)]
    K.marker('track_0', path[0])
    for i, p in enumerate(path):
        K.marker(f'track_{i}', p)
    # rails along the whole path
    for off in (-0.9, 0.9):
        K.tube([(p[0] + off, p[1] + 0.25, p[2]) for p in path], 0.14, M['rail'])
    # ties + timber bents every ~2.5 m
    import mathutils
    def lerp(a, b, t):
        return tuple(a[j] + (b[j] - a[j]) * t for j in range(3))
    for i in range(len(path) - 1):
        a, b = path[i], path[i + 1]
        L = math.dist(a, b)
        n = max(1, int(L / 1.6))
        for k in range(n):
            q = lerp(a, b, k / n)
            yaw = math.atan2(b[0] - a[0], b[2] - a[2])
            K.box((2.4, 0.2, 0.45), q, M['coaster'], bevel=0.0, col=None, yaw=yaw)
            if k % 2 == 0:
                for off in (-1.0, 1.0):
                    bx, by, bz = rot((off, 0, 0), yaw, q)
                    K.box((0.35, by + 6, 0.35), (bx, (by - 6) / 2, bz), M['coaster'], bevel=0.0, col=None)
                if k % 4 == 0:
                    K.box((2.4, 0.25, 0.25), (q[0], q[1] - 3, q[2]), M['coaster'], bevel=0.0, col=None, yaw=yaw)
    # the summit platform (top Y+32 at the crest) where the reel waits
    K.slab((-1, Y + 32, -462), (5, Y + 32.4, -455), M['plank'], bevel=0.05)
    for (x, z) in ((-0.8, -461.8), (4.8, -461.8), (-0.8, -455.2), (4.8, -455.2)):
        K.box((0.4, 34, 0.4), (x, Y + 15, z), M['coaster'], bevel=0.0, col=None)
    K.marker('summit', (2, Y + 32.4, -458.5))
    K.slab((-1.6, Y + 30, -452), (1.6, Y + 30.4, -447.5), M['plank'], bevel=0.05)
    K.marker('catwalk', (0, Y + 30.4, -449.5))
    for k, (x, y, z) in enumerate(((0.6, Y + 31.2, -453.6),)):
        K.slab((x - 1.0, y - 0.3, z - 0.6), (x + 1.0, y, z + 0.6), M['coaster'], bevel=0.05)
    from zoo import film_reel
    place(film_reel(M), (2, Y + 34.4, -460.5), 0, dyn='REEL')
    # fireworks mortars on the ground (decor; the chapter launches the bursts)
    for k in range(5):
        K.cyl(0.6, 2, (-20 + k * 10, -5, -480), M['red'], seg=10, col=None)
    K.marker('cp_G', (0, Y + 5.3, -404))


# ====================================================================== build
def build():
    K.reset()
    Z._POSTS.clear()
    M = materials()
    if want('A'):
        area_A(M)
        tin_soldier(M)
    if want('B'):
        lantern_spirit(M)
    if want('C'):
        outlaw_crow(M)
    if want('F'):
        ghost(M)
    for a in 'BCDEFG':
        if want(a) and ('area_' + a) in globals():
            globals()['area_' + a](M)
    return M


REFS = {'A': [(0, 0, 26), (0, 1.2, -12), (0, 4.4, -19)], 'B': [(0, 0, -54), (0, 0.7, -79)], 'C': [(-5, 0.7, -153), (0, 0.6, -194)], 'D': [(0, 0.6, -206)], 'E': [(0, 0.6, -288), (12, 12, -282)], 'F': [(0, 12, -340), (-16, 12, -354)], 'G': [(0, 17, -404), (2, 44.4, -458)]}
SHOTS = {
    'A': [((0, 9, 34), (0, 8, -10)), ((10, 4, 0), (-4, 6, -24)), ((-14, 3, 22), (-6, 5, 2)), ((8, 14, -6), (0, 6, -24))],
    'B': [((0, 10, -52), (0, 4, -86)), ((-10, 4, -72), (0, 3, -80)), ((12, 6, -100), (0, 2, -112))],
    'C': [((0, 8, -126), (-4, 5, -170)), ((-12, 4, -146), (-22, 5, -165)), ((0, 5, -188), (0, 5, -200))],
    'D': [((0, 6, -205), (0, 1, -222)), ((3, 4, -221), (0, 1, -236))],
    'E': [((0, 10, -250), (8, 6, -290)), ((-4, 16, -296), (12, 12, -280))],
    'F': [((0, 18, -326), (0, 16, -334)), ((0, 17, -342), (-16, 16, -360)), ((14, 15, -350), (21, 14, -358))],
    'G': [((-6, 22, -404), (4, 30, -450)), ((20, 40, -430), (6, 36, -460))],
}

if __name__ == '__main__':
    if os.environ.get('PART'):
        ONLY.clear()
        ONLY.add(os.environ['PART'])
        build()
        Z.save_part('park', os.environ['PART'])
        sys.exit(0)
    if os.environ.get('ASSEMBLE'):
        Z.assemble('park', 'ABCDEFG', ao_edge=14.0)
        sys.exit(0)
    build()
    if not FAST:
        K.merge_statics(40.0)
        K.bake_ao(samples=4, distance=4.0, max_edge=7.0)
        K.finish('park', ao=False, merge=False)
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
            K.render(f'park_{tag}', [sh], res=(960, 540), samples=int(os.environ.get('SAMPLES', 16)), sun=(50, 35), sky=(0.6, 0.7, 0.92), strength=3.5, world=0.9)

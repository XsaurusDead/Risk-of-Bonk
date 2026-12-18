"""Prologue — "The House, Someday": Nico & Eileen's own apartment (rebuilt from Nico's walk-through
video), real scale. They're old here, many years from now, and it still looks like home.

Run:  <blender python> duo/tools/blender/house.py [--preview]

Plan (game coords, metres; floor y 0, ceilings 2.5; the start camera looks towards -z):
  living / bedroom   x -8..4,  z -5..4    black glossy tiles, white-painted brick wall (north), posters,
                                          box-spring bed, white coffee table, pellet stove, TV sideboard,
                                          Klopsi's wooden enclosure, gaming corner, Nanami's terrarium
  hallway            x 4..11,  z -1.5..1  terracotta tiles, pine panel ceiling, round arches, pine doors
  kitchen            x 5..11,  z -6.5..-1.5  white units, wood-stripe worktop, side-by-side fridge, oven tower
  bathroom           x 6..11,  z 1..5     white tiles, raised platform with LED spots, corner tub (blue
                                          light), corner shower, double vanity with a black top
Outer walls are one-sided (the camera looks in from outside like a doll's house); walls between rooms
are solid and stop the camera.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402

K.reset()
H = 2.5  # ceiling height

# ---------------------------------------------------------------- materials
black_tiles = K.mat('black_tiles', 0x121214, tex='tiles_large', tile=2.4, rough=0.12, clearcoat=0.8, normal=0.3)
terracotta = K.mat('terracotta', 0xb8643a, tex='tiles_large', tile=1.6, rough=0.4, normal=0.4)
bath_floor = K.mat('bath_floor', 0xe9dfcc, tex='tiles_large', tile=1.2, rough=0.35, normal=0.3)
white_wall = K.mat('white_wall', 0xf1efe9, tex='plaster', tile=2.0, rough=0.9, cull=True)
white_wall2 = K.mat('white_wall2', 0xf1efe9, tex='plaster', tile=2.0, rough=0.9)
brick_white = K.mat('brick_white', 0xecebe6, tex='brick', tile=1.3, rough=0.85, normal=0.7, cull=True)
brick_white2 = K.mat('brick_white2', 0xecebe6, tex='brick', tile=1.3, rough=0.85, normal=0.7)
bath_tiles = K.mat('bath_tiles', 0xf4f2ee, tex='tiles', tile=1.2, rough=0.25, cull=True)
pine_ceiling = K.mat('pine_ceiling', 0xa8703c, tex='wood_planks', tile=1.4, rough=0.55, cull=True)
white_ceiling = K.mat('white_ceiling', 0xf4f4f2, tex='wood_planks', tile=1.0, rough=0.6, normal=0.25, cull=True)
pine = K.mat('pine', 0xb98048, tex='wood_grain', tile=0.9, rough=0.5)
oak = K.mat('oak', 0xc9a77a, tex='wood_grain', tile=0.8, rough=0.5)
worktop = K.mat('worktop', 0x8a5a32, tex='wood_planks', tile=0.35, rough=0.4, clearcoat=0.3)
backsplash = K.mat('backsplash', 0xa8784a, tex='wood_grain', tile=1.0, rough=0.5)
gloss_white = K.mat('gloss_white', 0xf6f6f4, tex='plastic', tile=1, rough=0.18, clearcoat=0.6)
steel = K.mat('steel', 0xc4c8ce, tex='metal', tile=0.8, rough=0.25, metal=1.0)
steel_dark = K.mat('steel_dark', 0x55595f, tex='metal', tile=0.8, rough=0.3, metal=0.9)
black_plastic = K.mat('black_plastic', 0x17171a, tex='plastic', tile=1, rough=0.35)
dark_fabric = K.mat('dark_fabric', 0x34353a, tex='fabric', tile=0.4, rough=0.85)
blanket = K.mat('blanket', 0x2b3550, tex='fabric', tile=0.3, rough=0.9)
pillow = K.mat('pillow', 0xf2f2ee, tex='fabric', tile=0.3, rough=0.9)
glass = K.mat('glass', 0xdff0ff, rough=0.05, alpha=0.25)
mirror = K.mat('mirror', 0xd8dde4, rough=0.02, metal=1.0)
ceramic = K.mat('ceramic', 0xf6f6f4, rough=0.12, clearcoat=0.6)
black_top = K.mat('black_top', 0x161618, tex='marble', tile=1.2, rough=0.15, clearcoat=0.6)
cardboard = K.mat('cardboard', 0xa98257, tex='cardboard', tile=0.8, rough=0.85)
tape = K.mat('tape', 0xd8c08a, rough=0.4)
blind = K.mat('blind', 0xe8e6e0, tex='fabric', tile=0.25, rough=0.8)
night = K.mat('night_window', 0x1a2240, emit=0x24306a, emit_strength=0.5, rough=0.2, cull=True)
plant = K.mat('plant', 0x3f6f3a, tex='leaves', tile=0.5, rough=0.7)
pot = K.mat('pot', 0xe8e6e0, rough=0.4)
led_blue = K.mat('led_blue', 0x6aa8ff, emit=0x4a8aff, emit_strength=6, rough=0.3)
led_warm = K.mat('led_warm', 0xffe0b0, emit=0xffd090, emit_strength=5, rough=0.3)
spot = K.mat('spot', 0xfff0d0, emit=0xffe8c0, emit_strength=4, rough=0.3)
screen_off = K.mat('screen_off', 0x0c0c10, rough=0.08, clearcoat=0.8)
screen_on = K.mat('screen_on', 0x1a2a4a, emit=0x4a70c8, emit_strength=1.2, rough=0.1)
screen_on2 = K.mat('screen_on2', 0x2a1a3a, emit=0xa040c0, emit_strength=1.0, rough=0.1)
osb = K.mat('osb', 0xc8a060, tex='cardboard', tile=0.5, rough=0.8)
terra_glow = K.mat('terra_glow', 0xff9a40, emit=0xff8a30, emit_strength=2.5, rough=0.6)
sand_red = K.mat('sand_red', 0xd07a40, tex='sand', tile=0.4, rough=1.0)
fire = K.mat('fire', 0xff8a2a, emit=0xff6a10, emit_strength=5, rough=0.5)
red = K.mat('red', 0xb8222a, tex='plastic', tile=1, rough=0.3, clearcoat=0.5)
blue = K.mat('toaster_blue', 0x1f3a8a, rough=0.25, clearcoat=0.7)
posters = [K.mat(f'poster{i}', c, tex='paper', tile=0.5, rough=0.7, emit=c, emit_strength=0.15) for i, c in enumerate([0x2a4a8a, 0xe8e0d0, 0x8a2a5a])]
dog_pic = K.mat('dog_pic', 0x8a6a4a, tex='noise', tile=0.4, rough=0.6)

# ---------------------------------------------------------------- floors & ceilings
K.slab((-8.2, -0.2, -5.2), (4.0, 0, 4.2), black_tiles, bevel=0)
K.slab((4.0, -0.2, -6.7), (11.2, 0, 1.0), terracotta, bevel=0)
K.slab((6.0, -0.2, 1.0), (11.2, 0, 5.2), bath_floor, bevel=0)
K.plane((12.0, 9.0), (-2.0, H, -0.5), white_ceiling, pitch=180, col=None)
K.plane((7.0, 2.5), (7.5, H, -0.25), pine_ceiling, pitch=180, col=None)
K.plane((6.0, 5.0), (8.0, H, -4.0), pine_ceiling, pitch=180, col=None)
K.plane((5.0, 4.0), (8.5, H, 3.0), white_ceiling, pitch=180, col=None)
# a grout line along the black tiles, like the floor LED strip in the video
for x in (-6, -2, 2):
    K.cyl(0.05, 0.02, (x, 0.0, 3.6), led_warm, seg=10, col=None, shadow=False)


def wall_plane(w, h, pos, mat, yaw):
    """One-sided wall face (pitch 90 stands it up facing +z at yaw 0)."""
    return K.plane((w, h), pos, mat, pitch=90, yaw=yaw, col=None)


# ---------------------------------------------------------------- outer walls (one-sided) + colliders
wall_plane(12.0, H, (-2.0, H / 2, -5.0), brick_white, 0)                 # living north: painted brick
wall_plane(9.0, H, (-8.0, H / 2, -0.5), white_wall, math.pi / 2)          # living west
wall_plane(6.0, H, (8.0, H / 2, -6.5), white_wall, 0)                     # kitchen north
wall_plane(5.0, H, (11.0, H / 2, -4.0), white_wall, -math.pi / 2)         # kitchen east
wall_plane(2.5, H, (11.0, H / 2, -0.25), white_wall, -math.pi / 2)        # hallway east (entrance)
wall_plane(4.0, H, (11.0, H / 2, 3.0), bath_tiles, -math.pi / 2)          # bathroom east
for (mn, mx) in [((-8.4, 0, -5.4), (4.2, H, -5.0)), ((-8.4, 0, -5.4), (-8.0, H, 4.4)), ((5.0, 0, -6.9), (11.4, H, -6.5)),
                 ((11.0, 0, -6.9), (11.4, H, 5.4)), ((6.0, 0, 5.0), (11.4, H, 5.4)), ((-8.4, 0, 4.0), (4.0, H, 4.4))]:
    K.col_box(mn, mx, cam=0)
K.col_box((4.0, 0, 1.0), (6.0, H, 4.4), cam=0)  # nothing south of the hallway west of the bathroom

# ---------------------------------------------------------------- inner walls (solid, the camera stays out)
# living | hallway (x = 4) with a round arch at z -1.2..0.4
def arch_wall(x0, x1, z0, z1, gap0, gap1, along, mat_a, mat_b, top=2.1):
    """A straight wall with a round-topped opening between gap0..gap1 along `along` ('x' or 'z')."""
    t = 0.14
    if along == 'z':
        K.slab((x0, 0, z0), (x1, H, gap0), mat_a, bevel=0.0)
        K.slab((x0, 0, gap1), (x1, H, z1), mat_a, bevel=0.0)
        K.slab((x0, top, gap0), (x1, H, gap1), mat_a, bevel=0.0, col='box')
        for g in (gap0, gap1):  # rounded shoulders of the arch
            K.cyl(0.22, x1 - x0 + 0.02, ((x0 + x1) / 2, top, g + (0.2 if g == gap0 else -0.2)), mat_b, axis='x', seg=16, col=None)
    else:
        K.slab((x0, 0, z0), (gap0, H, z1), mat_a, bevel=0.0)
        K.slab((gap1, 0, z0), (x1, H, z1), mat_a, bevel=0.0)
        K.slab((gap0, top, z0), (gap1, H, z1), mat_a, bevel=0.0, col='box')
        for g in (gap0, gap1):
            K.cyl(0.22, z1 - z0 + 0.02, (g + (0.2 if g == gap0 else -0.2), top, (z0 + z1) / 2), mat_b, axis='z', seg=16, col=None)


arch_wall(3.86, 4.0, -5.0, 1.0, -1.2, 0.4, 'z', brick_white2, white_wall2)
K.slab((4.86, 0, -6.5), (5.0, H, -1.64), white_wall2, bevel=0)  # kitchen west wall
# hallway | kitchen (z = -1.5) with the kitchen arch at x 6.4..7.6
arch_wall(4.0, 11.0, -1.64, -1.5, 6.4, 7.6, 'x', white_wall2, white_wall2)
# hallway | bathroom (z = 1.0) with the bathroom door opening at x 6.6..7.5
K.slab((4.0, 0, 1.0), (6.6, H, 1.14), white_wall2, bevel=0)
K.slab((7.5, 0, 1.0), (11.0, H, 1.14), white_wall2, bevel=0)
K.slab((6.6, 2.05, 1.0), (7.5, H, 1.14), white_wall2, bevel=0)
# pine door frames + doors
for (x0, x1, z) in ((6.6, 7.5, 1.07),):
    for (a, b) in (((x0 - 0.06, 0, z - 0.1), (x0, 2.1, z + 0.1)), ((x1, 0, z - 0.1), (x1 + 0.06, 2.1, z + 0.1)), ((x0 - 0.06, 2.05, z - 0.1), (x1 + 0.06, 2.12, z + 0.1))):
        K.slab(a, b, pine, bevel=0.01, col=None)
# bathroom door swung open into the bathroom (panelled pine), entrance door at the hallway's east end
K.box((0.04, 2.02, 0.86), (6.66, 1.01, 1.6), pine, bevel=0.01, col='box')
for zz in (1.35, 1.85):
    K.box((0.02, 0.55, 0.3), (6.70, 1.5, zz), pine, bevel=0.03, col=None)
    K.box((0.02, 0.7, 0.3), (6.70, 0.6, zz), pine, bevel=0.03, col=None)
K.slab((10.92, 0, -0.75), (11.0, 2.05, 0.25), pine, bevel=0.01, col=None)
for y in (0.5, 1.3):
    K.box((0.02, 0.6, 0.7), (10.9, y + 0.3, -0.25), pine, bevel=0.03, col=None)
K.cyl(0.03, 0.14, (10.86, 1.0, 0.05), steel, axis='z', seg=10, col=None)
K.slab((9.9, 0, -0.7), (10.8, 0.02, 0.2), K.mat('doormat', 0x2a2a2a, tex='carpet', tile=0.4, rough=0.95), bevel=0, col=None)
# hallway details: intercom, the dog picture, ceiling light, coat hooks
K.slab((10.95, 1.2, 0.55), (11.0, 1.5, 0.75), gloss_white, bevel=0.01, col=None)
K.box((0.05, 0.22, 0.08), (10.93, 1.38, 0.62), black_plastic, bevel=0.01, col=None)
K.slab((8.3, 1.2, 0.98), (9.1, 1.85, 1.0), K.mat('pic_frame', 0x1a1a1a, rough=0.5), bevel=0.01, col=None)
K.slab((8.35, 1.25, 0.975), (9.05, 1.8, 0.985), dog_pic, bevel=0, col=None)
for x in (6.0, 9.0):
    K.cyl(0.16, 0.05, (x, H - 0.05, -0.25), led_warm, seg=16, col=None, shadow=False)

# ---------------------------------------------------------------- KITCHEN
# north counter run (z -6.5..-5.9): white units, wood-stripe top, wooden backsplash, uppers, hood
K.slab((5.9, 0, -6.5), (10.9, 0.86, -5.9), gloss_white, bevel=0.01, col='box')
K.slab((5.88, 0.86, -6.52), (10.92, 0.9, -5.86), worktop, bevel=0.01, col='box')
K.slab((5.9, 0.9, -6.5), (10.9, 1.5, -6.47), backsplash, bevel=0, col=None)
for i, x in enumerate([6.0, 6.6, 7.2, 7.8, 8.4, 9.0, 9.6, 10.2]):
    for y in (0.25, 0.62):
        K.cyl(0.012, 0.4, (x + 0.3, y, -5.87), steel, axis='x', seg=6, col=None)
    K.box((0.005, 0.84, 0.02), (x, 0.43, -5.89), K.mat('gap', 0xbcbcbc, rough=0.6), bevel=0, col=None)
for x0 in (5.9, 6.6, 9.9):
    K.slab((x0, 1.5, -6.5), (x0 + 0.68, 2.2, -6.15), gloss_white, bevel=0.01, col='box')
K.slab((7.3, 1.55, -6.5), (8.0, 2.2, -6.15), K.mat('glass_door', 0xb0b8c0, rough=0.2, metal=0.4, alpha=0.8), bevel=0.01, col='box')
K.slab((8.3, 1.7, -6.5), (9.5, 1.78, -6.1), steel, bevel=0.01, col=None)          # hood
K.slab((8.75, 1.78, -6.5), (9.05, H, -6.3), steel, bevel=0.01, col=None)          # chimney
K.slab((8.35, 0.9, -6.45), (9.45, 0.91, -5.95), black_top, bevel=0, col=None)     # hob
for (x, z) in ((8.6, -6.3), (9.2, -6.3), (8.6, -6.08), (9.2, -6.08)):
    K.cyl(0.08, 0.005, (x, 0.91, z), K.mat('ring', 0x333338, rough=0.4), seg=16, col=None)
# east run with the sink under the window (x 10.3..10.9, z -6.5..-3.4)
K.slab((10.3, 0, -5.9), (10.9, 0.86, -3.4), gloss_white, bevel=0.01, col='box')
K.slab((10.26, 0.86, -5.9), (10.92, 0.9, -3.4), worktop, bevel=0.01, col='box')
K.slab((10.4, 0.82, -5.1), (10.8, 0.91, -4.4), steel, bevel=0.02, col=None)
K.tube([(10.85, 0.9, -4.75), (10.85, 1.2, -4.75), (10.6, 1.25, -4.75)], 0.015, steel)
K.plane((1.6, 1.0), (10.98, 1.55, -4.8), night, pitch=90, yaw=-math.pi / 2, col=None)
K.slab((10.9, 1.7, -5.6), (10.99, 2.05, -4.0), blind, bevel=0.02, col=None)
K.cyl(0.14, 0.03, (10.97, 2.2, -4.8), K.mat('clock', 0xf2f2f0, rough=0.4), axis='x', seg=24, col=None)
# west wall: the side-by-side fridge and the oven tower (the box sits on the fridge)
K.slab((5.0, 0, -3.3), (5.75, 1.8, -2.35), steel, bevel=0.02)
K.box((0.005, 1.7, 0.01), (5.755, 0.9, -2.83), K.mat('gap', 0xbcbcbc), bevel=0, col=None)
K.slab((5.75, 0.9, -3.15), (5.77, 1.25, -2.9), black_plastic, bevel=0.005, col=None)   # ice dispenser
K.cyl(0.015, 0.8, (5.79, 0.95, -2.9), steel, seg=6, col=None)
K.cyl(0.015, 0.8, (5.79, 0.95, -2.76), steel, seg=6, col=None)
K.marker('fridge_top', (5.4, 1.8, -2.8))
K.slab((5.0, 0, -4.6), (5.65, 2.2, -3.35), gloss_white, bevel=0.01)
K.slab((5.65, 0.55, -4.5), (5.67, 1.15, -3.45), steel_dark, bevel=0.005, col=None)   # oven
K.slab((5.66, 0.95, -4.45), (5.68, 1.1, -3.5), glass, bevel=0, col=None)
K.slab((5.65, 1.3, -4.5), (5.67, 1.65, -3.45), black_plastic, bevel=0.005, col=None)  # microwave niche
K.cyl(0.012, 0.9, (5.7, 1.18, -3.98), steel, axis='z', seg=6, col=None)
# a two-step kitchen step stool to climb on (old knees): 0.45 and 0.9 m
K.slab((6.45, 0, -3.25), (6.85, 0.45, -2.45), gloss_white, bevel=0.03)
K.slab((6.05, 0, -3.25), (6.45, 0.9, -2.45), gloss_white, bevel=0.03)
for (x0, y) in ((6.45, 0.45), (6.05, 0.9)):
    K.slab((x0 + 0.03, y, -3.2), (x0 + 0.37, y + 0.012, -2.5), K.mat('grip', 0x3a3a3e, tex='diamond_plate', tile=0.2, rough=0.6), bevel=0, col=None)
# worktop clutter: blue toaster, kettle, air fryer, bread bag, kitchen roll, cutting board
K.box((0.32, 0.2, 0.18), (6.3, 1.0, -6.2), blue, bevel=0.05, col=None)
K.lathe([(0, 0), (0.09, 0), (0.1, 0.12), (0.08, 0.22), (0, 0.24)], (6.9, 0.9, -6.2), steel, seg=16, col=None)
K.box((0.3, 0.3, 0.3), (7.6, 1.05, -6.2), black_plastic, bevel=0.06, col=None)
K.cyl(0.06, 0.28, (9.7, 0.9, -6.25), pillow, seg=12, col=None)
K.box((0.45, 0.01, 0.3), (8.1, 0.91, -6.1), K.mat('board', 0xd8e8d8, rough=0.3), bevel=0.005, col=None)
K.box((0.3, 0.25, 0.2), (10.6, 1.03, -3.7), K.mat('bread_bag', 0xe0c880, tex='paper', tile=0.3, rough=0.7), bevel=0.04, col=None)
# bins under the open counter end, and the hidden photo on top of the upper cabinet
K.marker('photo_kitchen', (6.25, 2.42, -6.3))
# THE box: "DO NOT OPEN — NICO" (breakable dyn) on the fridge, the reel inside (dyn item)
K.box((0.6, 0.45, 0.55), (5.38, 1.8 + 0.225, -2.8), cardboard, bevel=0.02, dyn='DYN_box_nico')
K.box((0.61, 0.005, 0.1), (5.38, 2.255, -2.8), tape, bevel=0, col=None, dyn='DYN_box_tape')
K.text('DO NOT OPEN', (5.687, 2.08, -2.8), 0.07, K.mat('marker_red', 0xb01818, rough=0.8), yaw=math.pi / 2, depth=0.004, dyn='DYN_box_label1')
K.text('— NICO', (5.687, 1.97, -2.8), 0.06, K.mat('marker_red', 0xb01818), yaw=math.pi / 2, depth=0.004, dyn='DYN_box_label2')
reel = K.join([
    K.cyl(0.2, 0.05, (0, 0, 0), K.mat('reel_metal', 0x9aa0aa, rough=0.25, metal=1.0), axis='z', seg=32, col=None),
    K.torus(0.17, 0.03, (0, 0, 0), K.mat('film', 0x1a1410, rough=0.4, emit=0xffb040, emit_strength=0.3), axis='z', seg=32, seg2=6),
], dyn='DYN_reel')
reel.location = K.B((5.38, 2.03, -2.8))
# the Klopsi-proof gate in the kitchen arch (dyn), its latch on the hallway side
gate = []
for k in range(9):
    gate.append(K.cyl(0.018, 1.5, (6.45 + k * 0.137, 0, -1.57), gloss_white, seg=8, col=None))
gate.append(K.box((1.2, 0.05, 0.05), (7.0, 1.48, -1.57), gloss_white, bevel=0.01, col=None))
gate.append(K.box((1.2, 0.05, 0.05), (7.0, 0.05, -1.57), gloss_white, bevel=0.01, col=None))
gate.append(K.text('KLOPSI-PROOF', (7.0, 1.3, -1.54), 0.06, red, depth=0.01))
K.join(gate, dyn='DYN_gate')
K.marker('gate_latch', (7.75, 0, -1.2))
K.box((0.12, 0.08, 0.06), (7.66, 1.2, -1.48), red, bevel=0.02, col=None, dyn='DYN_latch')

# ---------------------------------------------------------------- BATHROOM
K.slab((8.4, 0, 1.14), (11.0, 0.18, 5.0), bath_floor, bevel=0.02)          # raised platform
for z in (1.8, 2.8, 3.8):
    K.cyl(0.04, 0.02, (8.39, 0.09, z), led_warm, axis='x', seg=10, col=None, shadow=False)
wall_plane(4.86, 0.08, (11.0 - 0.005, 1.25, 3.07), K.mat('tile_border', 0x8a8070, tex='tiles', tile=0.2, rough=0.4, cull=True), -math.pi / 2)
# corner tub (blue light inside)
K.lathe([(0, 0), (1.0, 0), (1.05, 0.55), (0.98, 0.58), (0, 0.58)], (10.1, 0.18, 4.1), ceramic, seg=28, col='cyl')
K.cyl(0.85, 0.02, (10.1, 0.62, 4.1), led_blue, seg=24, col=None, shadow=False)
K.marker('photo_bath', (10.0, 1.05, 4.0))
# corner shower
K.cyl(0.85, 0.12, (6.85, 0, 4.15), ceramic, seg=24, col='cyl', r2=0.85)
K.tube([(6.0, 2.05, 3.3), (6.6, 2.05, 3.35), (7.3, 2.05, 3.7), (7.7, 2.05, 4.3), (7.75, 2.05, 5.0)], 0.02, steel)
for k in range(5):
    a = math.pi * 0.5 * (k + 0.5) / 5
    K.box((0.02, 1.9, 0.5), (6.0 + math.sin(a) * 1.7, 1.07, 5.0 - math.cos(a) * 1.7), glass, bevel=0, yaw=a, col=None, shadow=False)
K.tube([(6.15, 0.3, 4.85), (6.15, 1.95, 4.85), (6.35, 2.1, 4.75)], 0.015, steel)
# double vanity with a black top + mirror cabinet, washing machine, towel radiator, toilet, window
K.slab((6.0, 0, 1.5), (6.55, 0.82, 3.1), gloss_white, bevel=0.01)
K.slab((5.98, 0.82, 1.48), (6.6, 0.86, 3.12), black_top, bevel=0.01)
for z in (1.9, 2.7):
    K.lathe([(0, 0), (0.2, 0.0), (0.22, 0.04), (0, 0.04)], (6.3, 0.86, z), ceramic, seg=20, col=None)
    K.tube([(6.08, 0.86, z), (6.08, 1.0, z), (6.18, 1.02, z)], 0.012, steel)
K.slab((6.0, 1.15, 1.5), (6.14, 1.85, 3.1), mirror, bevel=0.01, col=None)
K.box((0.6, 0.85, 0.6), (8.9, 0.6, 4.6), gloss_white, bevel=0.04)
K.cyl(0.2, 0.02, (8.9, 0.68, 4.29), K.mat('porthole', 0x2a3040, rough=0.1, clearcoat=0.8), axis='z', seg=24, col=None)
K.slab((10.94, 0.6, 1.6), (11.0, 1.8, 2.2), gloss_white, bevel=0.01, col=None)
for y in (0.7, 0.9, 1.1, 1.3, 1.5, 1.7):
    K.cyl(0.015, 0.6, (10.92, y, 1.9), gloss_white, axis='z', seg=6, col=None)
K.slab((10.86, 1.1, 1.62), (10.9, 1.75, 2.18), K.mat('towel', 0xc8a03a, tex='fabric', tile=0.2, rough=0.9), bevel=0.02, col=None)
K.box((0.36, 0.38, 0.55), (7.7, 0.4, 4.7), ceramic, bevel=0.1)
K.slab((7.55, 0.6, 4.95), (7.85, 1.1, 5.0), gloss_white, bevel=0.01, col=None)
K.plane((1.5, 0.8), (8.75, 1.7, 4.98), night, pitch=90, yaw=math.pi, col=None)
K.slab((6.0, 0, 1.15), (6.5, 1.9, 1.45), red, bevel=0.02)    # the red cabinet by the door

# ---------------------------------------------------------------- LIVING / BEDROOM
# box-spring bed against the brick wall, dark grey, rumpled blanket, pillows
BX, BZ = -1.4, -3.9
K.slab((BX - 1.0, 0.0, BZ - 1.05), (BX + 1.0, 0.45, BZ + 1.05), dark_fabric, bevel=0.06)
K.slab((BX - 0.98, 0.45, BZ - 1.0), (BX + 0.98, 0.65, BZ + 1.02), K.mat('mattress', 0xe6e2dc, tex='fabric', tile=0.3, rough=0.9), bevel=0.06)
K.slab((BX - 1.05, 0.0, -5.0), (BX + 1.05, 1.15, -4.85), dark_fabric, bevel=0.05)
for dx in (-0.45, 0.45):
    K.box((0.6, 0.18, 0.4), (BX + dx, 0.74, -4.55), pillow, bevel=0.08, col=None)
K.box((1.7, 0.16, 1.2), (BX + 0.05, 0.72, BZ + 0.3), blanket, bevel=0.07, yaw=0.08, col=None)
K.sphere(0.16, (BX + 0.6, 0.78, BZ - 0.2), K.mat('plush', 0xd8803a, rough=0.9), seg=12, col=None)
# three posters with spotlights and small plant shelves on the brick wall
for i, x in enumerate((BX - 1.0, BX, BX + 1.0)):
    K.slab((x - 0.3, 1.25, -4.99), (x + 0.3, 2.05, -4.97), K.mat('poster_frame', 0x111111, rough=0.4), bevel=0.005, col=None)
    K.slab((x - 0.27, 1.28, -4.97), (x + 0.27, 2.02, -4.96), posters[i], bevel=0, col=None)
    K.cyl(0.04, 0.08, (x, 2.15, -4.92), spot, axis='z', seg=10, col=None, shadow=False)
for x in (BX - 0.5, BX + 0.5):
    K.slab((x - 0.15, 1.5, -5.0), (x + 0.15, 1.53, -4.85), oak, bevel=0.005, col=None)
    K.lathe([(0, 0), (0.05, 0), (0.06, 0.09), (0, 0.09)], (x, 1.53, -4.92), pot, seg=12, col=None)
    K.sphere(0.09, (x, 1.67, -4.92), plant, seg=10, scale=(1, 0.8, 1), col=None)
# Klopsi's wooden enclosure (wood frame + glass) left of the bed
KX = -3.4
K.slab((KX - 0.65, 0, -4.95), (KX + 0.65, 0.12, -4.25), oak, bevel=0.01)
for (x, z) in ((KX - 0.63, -4.93), (KX + 0.63, -4.93), (KX - 0.63, -4.27), (KX + 0.63, -4.27)):
    K.box((0.05, 0.6, 0.05), (x, 0.42, z), oak, bevel=0.005, col=None)
K.slab((KX - 0.65, 0.7, -4.95), (KX + 0.65, 0.74, -4.25), oak, bevel=0.005, col=None)
K.slab((KX - 0.62, 0.12, -4.27), (KX + 0.62, 0.7, -4.25), glass, bevel=0, col=None, shadow=False)
K.col_box((KX - 0.65, 0, -4.95), (KX + 0.65, 0.74, -4.25))
K.slab((KX - 0.6, 0.12, -4.92), (KX + 0.6, 0.16, -4.3), K.mat('bedding', 0xe8d4a0, tex='sand', tile=0.3, rough=1), bevel=0, col=None)
K.torus(0.14, 0.02, (KX + 0.35, 0.32, -4.6), K.mat('wheel', 0xe06a2a, rough=0.4), axis='z', seg=20, seg2=6)
K.box((0.28, 0.16, 0.2), (KX - 0.3, 0.24, -4.6), oak, bevel=0.03, col=None)
# white high-gloss coffee table (U-legs) with mugs and candles — the projector goes on it
CX, CZ = -1.2, -1.4
K.slab((CX - 0.6, 0.38, CZ - 0.32), (CX + 0.6, 0.44, CZ + 0.32), gloss_white, bevel=0.02)
for dx in (-0.57, 0.57):
    K.slab((CX + dx - 0.03, 0.0, CZ - 0.32), (CX + dx + 0.03, 0.4, CZ + 0.32), gloss_white, bevel=0.01, col=None)
for (dx, c) in ((-0.4, 0x30a8a0), (0.35, 0xc83a2a)):
    K.lathe([(0, 0), (0.04, 0), (0.045, 0.1), (0, 0.1)], (CX + dx, 0.44, CZ + 0.15), K.mat(f'mug{c}', c, rough=0.3, clearcoat=0.5), seg=12, col=None)
K.lathe([(0, 0), (0.06, 0), (0.04, 0.2), (0.015, 0.28), (0, 0.28)], (CX + 0.1, 0.44, CZ - 0.15), black_plastic, seg=12, col=None)
K.marker('projector_spot', (CX, 0.44, CZ))
# blue LED floor lamp
K.cyl(0.12, 0.03, (0.45, 0, -4.75), black_plastic, seg=16, col=None)
K.cyl(0.03, 1.5, (0.45, 0.03, -4.75), led_blue, seg=10, col=None, shadow=False)
K.col_cyl((0.45, 0, -4.75), 0.12, 1.5)
# tall white shelf right of the lamp: the projector waits on top (dyn so it can wobble)
K.slab((0.9, 0, -5.0), (1.7, 2.1, -4.6), gloss_white, bevel=0.01, dyn='DYN_shelf')
K.marker('shelf_front', (1.3, 0, -4.1))
for row, y in enumerate((0.35, 0.85, 1.35, 1.75)):
    things = []
    for k in range(5):
        things.append(K.box((0.12, 0.25 + (k % 3) * 0.04, 0.22), (1.0 + k * 0.14, y + 0.14, -4.8), K.mat(f'shelf_thing{(row + k) % 4}', [0x2a2a3a, 0x8a2a4a, 0xd8c8a0, 0x3a5a3a][(row + k) % 4], tex='leather', tile=0.3, rough=0.6), bevel=0.01, col=None))
    K.join(things, dyn=f'DYN_books{row}')
proj = K.join([
    K.box((0.32, 0.12, 0.26), (0, 0.06, 0), K.mat('proj_body', 0xe8e8e6, rough=0.3, clearcoat=0.5), bevel=0.03, col=None),
    K.cyl(0.05, 0.05, (0, 0.06, 0.14), black_plastic, axis='z', seg=16, col=None),
    K.cyl(0.035, 0.01, (0, 0.06, 0.165), glass, axis='z', seg=16, col=None),
], dyn='DYN_projector')
K.origin_bottom(proj)
proj.location = K.B((1.3, 2.1, -4.8))
# pellet stove with the black tiled panel and its flue pipe (north-east corner)
K.slab((2.6, 0, -5.0), (3.86, H, -4.96), K.mat('black_panel', 0x18181a, tex='tiles_large', tile=1.2, rough=0.2, clearcoat=0.6), bevel=0, col=None)
K.slab((2.85, 0.0, -4.7), (3.55, 1.05, -4.1), K.mat('stove', 0xb8bcc0, rough=0.35, metal=0.5), bevel=0.04)
K.slab((2.95, 0.25, -4.1), (3.45, 0.8, -4.08), K.mat('stove_glass', 0x1a0a04, rough=0.05, clearcoat=0.9), bevel=0.01, col=None)
for k in range(3):
    K.cyl(0.05 - k * 0.01, 0.2 + k * 0.05, (3.1 + k * 0.12, 0.3, -4.2), fire, r2=0.0, seg=8, col=None, shadow=False)
for k in range(4):
    K.box((0.4, 0.015, 0.01), (3.2, 0.92 - k * 0.03, -4.09), steel_dark, bevel=0, col=None)
K.tube([(3.2, 1.05, -4.4), (3.2, 1.7, -4.4), (3.2, 1.85, -4.7), (3.2, 1.85, -4.98)], 0.07, steel_dark)
K.marker('fire', (3.2, 0.6, -4.0))
K.marker('plug_spot', (2.45, 0, -4.75))
# TV sideboard (oak + white) on the east wall, with the TV and a VR headset
K.slab((3.4, 0, 0.8), (3.86, 0.62, 3.4), oak, bevel=0.02)
for z in (1.45, 2.75):
    K.slab((3.38, 0.08, z - 0.6), (3.4, 0.56, z + 0.6), gloss_white, bevel=0.005, col=None)
K.slab((3.55, 0.62, 1.45), (3.65, 0.67, 2.75), black_plastic, bevel=0.01, col=None)
K.slab((3.58, 0.67, 1.3), (3.63, 1.4, 2.9), screen_off, bevel=0.01, col=None)
K.box((0.18, 0.1, 0.12), (3.6, 0.68, 3.15), gloss_white, bevel=0.04, col=None)
K.marker('outlet', (3.55, 0, 0.55))
K.slab((3.84, 0.28, 0.45), (3.86, 0.42, 0.65), gloss_white, bevel=0.005, col=None)
K.marker('screen', (3.84, 1.75, 2.1))
# west wall: two windows with zebra blinds and radiators, the balcony door between, plants on the sills
for z in (-3.0, 1.4):
    K.plane((1.2, 1.15), (-7.98, 1.575, z), night, pitch=90, yaw=math.pi / 2, col=None)
    K.slab((-7.97, 1.55, z - 0.62), (-7.9, 2.15, z + 0.62), blind, bevel=0.01, col=None)
    K.slab((-7.98, 0.95, z - 0.66), (-7.78, 1.0, z + 0.66), gloss_white, bevel=0.01, col=None)
    K.slab((-7.98, 0.25, z - 0.5), (-7.88, 0.85, z + 0.5), gloss_white, bevel=0.01, col=None)
    K.lathe([(0, 0), (0.06, 0), (0.07, 0.1), (0, 0.1)], (-7.88, 1.0, z + 0.4), pot, seg=10, col=None)
    K.sphere(0.12, (-7.88, 1.18, z + 0.4), plant, seg=10, scale=(1, 1.3, 1), col=None)
K.plane((0.9, 2.1), (-7.98, 1.05, -0.75), night, pitch=90, yaw=math.pi / 2, col=None)
K.slab((-7.97, 0, -1.25), (-7.92, 2.15, -0.25), gloss_white, bevel=0.01, col=None)
K.box((0.4, 0.8, 0.4), (-7.6, 0.4, 0.3), red, bevel=0.05)                         # mini fridge
# gaming corner on the brick wall's west end: white desk, two monitors, ring light, two chairs
K.slab((-7.6, 0.72, -5.0), (-4.6, 0.76, -4.3), gloss_white, bevel=0.01)
for x in (-7.5, -4.75):
    K.slab((x, 0, -4.95), (x + 0.08, 0.72, -4.35), gloss_white, bevel=0.005, col=None)
K.col_box((-7.6, 0, -5.0), (-4.6, 0.76, -4.3))
for (x, m) in ((-6.7, screen_on), (-5.6, screen_on2)):
    K.slab((x - 0.45, 0.95, -4.85), (x + 0.45, 1.45, -4.82), black_plastic, bevel=0.01, col=None)
    K.slab((x - 0.42, 0.98, -4.82), (x + 0.42, 1.42, -4.81), m, bevel=0, col=None, shadow=False)
    K.cyl(0.02, 0.2, (x, 0.76, -4.86), black_plastic, seg=8, col=None)
K.torus(0.16, 0.015, (-4.95, 1.55, -4.85), K.mat('ring_light', 0xffffff, emit=0xffffff, emit_strength=3), axis='z', seg=24, seg2=6)
K.cyl(0.012, 0.8, (-4.95, 0.76, -4.85), black_plastic, seg=6, col=None)
K.box((0.45, 0.02, 0.15), (-6.1, 0.77, -4.55), black_plastic, bevel=0.005, col=None)
K.lathe([(0, 0), (0.035, 0), (0.035, 0.12), (0.015, 0.16), (0, 0.16)], (-5.2, 0.76, -4.5), K.mat('can', 0xc81a1a, rough=0.3, metal=0.6), seg=10, col=None)
for x in (-6.7, -5.4):
    K.cyl(0.25, 0.08, (x, 0, -3.7), black_plastic, seg=5, col=None)
    K.cyl(0.03, 0.42, (x, 0.05, -3.7), steel, seg=8, col=None)
    K.slab((x - 0.27, 0.45, -3.95), (x + 0.27, 0.55, -3.45), K.mat('chair', 0xe6e2d8, tex='leather', tile=0.3, rough=0.5), bevel=0.06)
    K.slab((x - 0.27, 0.55, -3.45), (x + 0.27, 1.35, -3.35), K.mat('chair', 0xe6e2d8), bevel=0.08)
    K.box((0.4, 0.5, 0.04), (x, 1.0, -3.33), black_plastic, bevel=0.02, col=None)
K.slab((-7.3, 1.3, -4.99), (-6.8, 2.0, -4.97), posters[1], bevel=0, col=None)
# Nanami's terrarium (OSB box with a glass front and an orange heat lamp) on a white cabinet, west wall
TX, TZ = -7.45, -1.9
K.slab((TX - 0.45, 0, TZ - 0.7), (TX + 0.45, 0.55, TZ + 0.7), gloss_white, bevel=0.01)
K.slab((TX - 0.45, 0.55, TZ - 0.7), (TX + 0.45, 1.15, TZ + 0.7), osb, bevel=0.01, col='box')
K.slab((TX + 0.44, 0.6, TZ - 0.65), (TX + 0.46, 1.1, TZ + 0.65), glass, bevel=0, col=None, shadow=False)
K.slab((TX - 0.4, 0.6, TZ - 0.65), (TX + 0.43, 0.68, TZ + 0.65), sand_red, bevel=0, col=None)
K.slab((TX - 0.4, 1.06, TZ - 0.65), (TX + 0.43, 1.09, TZ + 0.65), terra_glow, bevel=0, col=None, shadow=False)
K.sphere(0.12, (TX, 0.7, TZ - 0.3), K.mat('rock', 0x8a6a4a, tex='stone', tile=0.3, rough=0.9), seg=10, scale=(1.5, 0.6, 1), col=None)
K.marker('photo_terra', (TX, 1.45, TZ))
# a daybed by the west window with the tall floor speakers either side (from the video)
K.slab((-7.95, 0, 0.9), (-6.3, 0.45, 2.9), dark_fabric, bevel=0.06)
K.box((1.5, 0.12, 1.7), (-7.1, 0.52, 1.9), K.mat('duvet', 0x2e2f34, tex='fabric', tile=0.3, rough=0.9), bevel=0.06, col=None)
for z in (0.6, 3.2):
    K.slab((-7.9, 0, z - 0.12), (-7.6, 1.1, z + 0.12), black_plastic, bevel=0.02)
    for y in (0.3, 0.7, 0.95):
        K.cyl(0.07 if y < 0.9 else 0.04, 0.01, (-7.59, y, z), steel_dark, axis='x', seg=14, col=None)
# ceiling lights
for (x, z) in ((-5.5, -2.0), (-1.5, -1.0), (2.0, 1.5)):
    K.slab((x - 0.4, H - 0.03, z - 0.08), (x + 0.4, H, z + 0.08), led_warm, bevel=0, col=None, shadow=False)

# ---------------------------------------------------------------- spawns & markers
K.marker('spawn_nico', (8.3, 0, -3.6), yaw=-math.pi / 2)
K.marker('spawn_eileen', (-1.4, 0, -0.2), yaw=math.pi)

K.finish('house', ao_distance=1.0, ao_edge=0.7, chunk=20)

if '--preview' in sys.argv:
    K.render('house', [((7.5, 1.6, -1.8), (6.0, 1.0, -5.0)), ((-1.0, 1.7, 3.6), (-1.5, 0.9, -4.0)), ((8.0, 1.6, 1.5), (9.5, 0.7, 4.5))],
             res=(960, 540), samples=24, sun=(60, 140), world=0.9, sky=(0.75, 0.72, 0.7), strength=1.0)

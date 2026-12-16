"""Prologue — "The House, Someday": old Nico & Eileen's cosy goth-victorian home, real scale.

Run:  <blender python> duo/tools/blender/house.py [--preview]
Ground floor (living room): x -7..7, z -5..5, y 0..3.4. Attic: floor at y 3.6, gable roof up to 7.2.
The front wall (+z) is left open like a doll's house so the camera always sees in; side walls are
one-sided and let the camera through. A stairwell (x 3.2..4.8, z 1..5.2) links the floors; its trapdoor
and folding ladder are dynamic (the chapter opens them).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402

K.reset()

floor_wood = K.mat('floor_wood', 0x5a3a26, tex='wood_planks', tile=2.2, rough=0.45, clearcoat=0.2, normal=0.25)
damask = K.mat('damask', 0x3a2346, tex='damask', tile=1.4, rough=0.8, cull=True)
wainscot = K.mat('wainscot', 0x241a1e, tex='wood_grain', tile=1.2, rough=0.5, cull=True)
trim = K.mat('trim', 0x2a1d1c, tex='wood_grain', tile=1, rough=0.45)
ceiling = K.mat('ceiling', 0x2c2430, tex='plaster', tile=2, rough=0.9, cull=True)
attic_wood = K.mat('attic_wood', 0x6b4d36, tex='wood_planks', tile=1.8, rough=0.7, normal=0.3)
beam = K.mat('beam', 0x4a3424, tex='bark', tile=1.5, rough=0.8)
roof_in = K.mat('roof_in', 0x3b2a22, tex='wood_planks', tile=1.2, rough=0.85, cull=True)
velvet = K.mat('velvet', 0x4a1f4f, tex='fabric', tile=0.6, rough=0.75)
velvet_dark = K.mat('velvet_dark', 0x241226, tex='fabric', tile=0.6, rough=0.8)
leather = K.mat('leather_chair', 0x5a1a22, tex='leather', tile=0.7, rough=0.55)
brass = K.mat('brass', 0xc8a24a, rough=0.3, metal=1.0)
iron = K.mat('iron', 0x2a2a2e, tex='metal', tile=1, rough=0.5, metal=0.8)
stone = K.mat('stone', 0x6c6670, tex='stone', tile=1.2, rough=0.85)
marble_black = K.mat('marble_black', 0x1d1b20, tex='marble', tile=1.5, rough=0.2, clearcoat=0.5)
rug = K.mat('rug', 0x5a1e2a, tex='carpet', tile=1, rough=0.95)
rug_border = K.mat('rug_border', 0xc8a24a, tex='carpet', tile=1, rough=0.95)
cardboard = K.mat('cardboard', 0xa98257, tex='cardboard', tile=1, rough=0.85)
tape = K.mat('tape', 0xd8c08a, rough=0.4)
paper = K.mat('paper', 0xefe6d2, tex='paper', tile=1, rough=0.8)
glass = K.mat('glass', 0xbfe0ff, rough=0.05, alpha=0.25)
fire = K.mat('fire', 0xff8a2a, emit=0xff6a10, emit_strength=6, rough=0.5)
ember = K.mat('ember', 0x3a1208, emit=0xff3a08, emit_strength=1.5, rough=0.8)
candle = K.mat('candle', 0x1a1a1a, rough=0.6)
flame = K.mat('flame', 0xffc46a, emit=0xffb040, emit_strength=8, rough=0.5)
moon = K.mat('moonlight', 0xa8c4ff, emit=0x8ab0ff, emit_strength=1.6, rough=0.2)
bulb = K.lamp_glow('bulb', 0xffd89a, 5.0)
screen = K.mat('screen', 0xf2f0ea, tex='fabric', tile=0.5, rough=0.9)
books = [K.mat(f'book{i}', c, tex='leather', tile=0.4, rough=0.6) for i, c in enumerate([0x5a1a22, 0x1e3a5a, 0x2a4a2a, 0x3a2a4a, 0x6a4a1a, 0x1a1a1a, 0x7a2a4a])]
cage_bar = K.mat('cage_bar', 0xd0d0d8, rough=0.3, metal=1.0)
sawdust = K.mat('sawdust', 0xe8d4a0, tex='sand', tile=0.5, rough=1.0)
sand_red = K.mat('sand_red', 0xc87a4a, tex='sand', tile=0.6, rough=1.0)
rock = K.mat('rock', 0x6a5a4a, tex='stone', tile=0.6, rough=0.9)
plant = K.mat('plant', 0x2f5a32, tex='leaves', tile=0.6, rough=0.7)

# ---------------------------------------------------------------- ground floor shell
K.slab((-7.2, -0.3, -5.2), (7.2, 0, 5.4), floor_wood, bevel=0.0)
# back wall + side walls (one-sided, camera passes through the sides)
K.plane((14.4, 3.4), (0, 1.7, -5.0), damask, pitch=90, col=None)
K.plane((10.0, 3.4), (-7.0, 1.7, 0), damask, pitch=90, yaw=math.pi / 2, col=None)
K.plane((10.0, 3.4), (7.0, 1.7, 0), damask, pitch=90, yaw=-math.pi / 2, col=None)
K.col_box((-7.4, 0, -5.4), (7.4, 3.4, -5.0))
K.col_box((-7.4, 0, -5.4), (-7.0, 3.4, 5.4), cam=0)
K.col_box((7.0, 0, -5.4), (7.4, 3.4, 5.4), cam=0)
K.col_box((-7.4, 0, 5.4), (7.4, 3.4, 5.8), cam=0)  # invisible front wall (doll's-house opening)
# wainscot + dado rail + crown moulding on the three walls
K.plane((14.0, 1.0), (0, 0.5, -4.98), wainscot, pitch=90, col=None)
K.plane((10.0, 1.0), (-6.98, 0.5, 0), wainscot, pitch=90, yaw=math.pi / 2, col=None)
K.plane((10.0, 1.0), (6.98, 0.5, 0), wainscot, pitch=90, yaw=-math.pi / 2, col=None)
K.slab((-7.0, 1.0, -5.0), (7.0, 1.08, -4.92), trim, bevel=0.01, col=None)
K.slab((-7.0, 3.25, -5.0), (7.0, 3.4, -4.88), trim, bevel=0.02, col=None)
K.slab((-7.0, 0, -5.0), (7.0, 0.14, -4.95), trim, bevel=0.01, col=None)
# the ceiling of the living room is the attic floor (with the stairwell hole)
af = attic_wood
K.slab((-7.2, 3.4, -5.2), (3.2, 3.6, 5.4), af, bevel=0.0)
K.slab((4.8, 3.4, -5.2), (7.2, 3.6, 5.4), af, bevel=0.0)
K.slab((3.2, 3.4, -5.2), (4.8, 3.6, 1.0), af, bevel=0.0)
K.plane((14.4, 10.6), (0, 3.39, 0.1), ceiling, pitch=180, col=None)
for x in (-5.5, -2.5, 0.5, 6.0):  # exposed ceiling beams
    K.slab((x - 0.12, 3.1, -5.0), (x + 0.12, 3.4, 5.4), beam, bevel=0.03, col=None)

# ---------------------------------------------------------------- living room furniture
# rug
K.slab((-3.2, 0, -1.8), (3.2, 0.03, 2.6), rug_border, bevel=0.0, col=None)
K.slab((-3.0, 0.005, -1.6), (3.0, 0.035, 2.4), rug, bevel=0.0, col=None)
# fireplace on the back wall (centre)
K.slab((-1.6, 0, -5.0), (1.6, 1.4, -4.4), stone, bevel=0.04)
K.slab((-0.9, 0, -4.95), (0.9, 1.0, -4.38), K.mat('hearth_dark', 0x120c0c, rough=0.9), bevel=0.02, col=None)
K.slab((-1.8, 1.4, -5.0), (1.8, 1.55, -4.25), marble_black, bevel=0.03)
K.slab((-1.4, 1.55, -5.0), (1.4, 3.4, -4.7), stone, bevel=0.04, col=None)
for k in range(3):
    K.cyl(0.09, 1.1, (-0.1 + k * 0.05, 0.12 + k * 0.09, -4.65), K.mat('log', 0x4a2e1a, tex='bark', tile=0.4, rough=0.9), axis='x', col=None)
for k in range(5):
    K.cyl(0.12 - k * 0.015, 0.35 + (k % 2) * 0.15, (-0.4 + k * 0.2, 0.2, -4.65), fire, r2=0.0, seg=8, col=None, shadow=False)
K.slab((-0.6, 0.02, -4.8), (0.6, 0.08, -4.5), ember, bevel=0.01, col=None)
K.marker('fire', (0, 0.6, -4.5))
# mantel decor: candles, a skull bookend, framed photos (the chapters to come)
for x in (-1.5, 1.5):
    K.lathe([(0, 0), (0.09, 0), (0.09, 0.35), (0, 0.35)], (x, 1.55, -4.6), candle, seg=12, col=None)
    K.sphere(0.04, (x, 1.95, -4.6), flame, seg=8, scale=(1, 1.8, 1), col=None, shadow=False)
K.sphere(0.13, (-0.9, 1.68, -4.6), K.mat('skull', 0xe8e2d0, rough=0.5), seg=12, scale=(1, 1.1, 1.15), col=None)
for i, c in enumerate([0x16683c, 0x8a6a3a, 0xc8282c, 0x3a2a6a, 0xd8e8ff, 0xc8a24a]):
    x = -0.6 + i * 0.26
    K.slab((x - 0.11, 1.55, -4.72), (x + 0.11, 1.83, -4.68), K.mat('pframe', 0x1a1a1a, rough=0.4), bevel=0.01, col=None)
    K.slab((x - 0.08, 1.58, -4.685), (x + 0.08, 1.8, -4.675), K.mat(f'pic{i}', c, rough=0.6), bevel=0.0, col=None)
# armchair (wingback) left of the fireplace and the sofa facing the screen
def armchair(cx, cz, yaw):
    parts = [
        K.box((0.9, 0.45, 0.85), (0, 0.22, 0), leather, bevel=0.08, col=None),
        K.box((0.9, 0.18, 0.8), (0, 0.54, 0.02), velvet, bevel=0.07, col=None),
        K.box((0.9, 1.0, 0.18), (0, 0.95, -0.38), leather, bevel=0.08, col=None),
        K.box((0.16, 0.42, 0.8), (-0.45, 0.7, 0), leather, bevel=0.06, col=None),
        K.box((0.16, 0.42, 0.8), (0.45, 0.7, 0), leather, bevel=0.06, col=None),
        K.box((0.2, 0.55, 0.3), (-0.42, 1.2, -0.3), leather, bevel=0.07, col=None),
        K.box((0.2, 0.55, 0.3), (0.42, 1.2, -0.3), leather, bevel=0.07, col=None),
    ]
    for dx in (-0.36, 0.36):
        for dz in (-0.32, 0.32):
            parts.append(K.cyl(0.04, 0.12, (dx, -0.1, dz), brass, seg=8, col=None))
    o = K.join(parts)
    o.rotation_euler = (0, 0, yaw)
    o.location = K.B((cx, 0.1, cz))
    K.add_col_for(o)
    return o
armchair(-3.4, -3.0, 0.5)
K.marker('armchair', (-3.4, 0.55, -3.0))
# sofa
sx, sz = -1.0, 3.0
K.slab((sx - 1.6, 0.1, sz - 0.45), (sx + 1.6, 0.5, sz + 0.45), velvet_dark, bevel=0.08)
for k in range(3):
    K.box((1.0, 0.18, 0.75), (sx - 1.05 + k * 1.05, 0.58, sz - 0.02), velvet, bevel=0.08, col=None)
K.slab((sx - 1.6, 0.5, sz + 0.3), (sx + 1.6, 1.15, sz + 0.5), velvet_dark, bevel=0.1)
K.slab((sx - 1.75, 0.1, sz - 0.45), (sx - 1.5, 0.8, sz + 0.5), velvet_dark, bevel=0.08)
K.slab((sx + 1.5, 0.1, sz - 0.45), (sx + 1.75, 0.8, sz + 0.5), velvet_dark, bevel=0.08)
for k, c in enumerate((0x8a2a3a, 0x2a2a3a)):
    K.box((0.4, 0.4, 0.14), (sx - 1.2 + k * 2.4, 0.85, sz + 0.2), K.mat(f'cushion{k}', c, tex='fabric', tile=0.4, rough=0.8), bevel=0.12, yaw=0.2 - k * 0.4, col=None)
# knitted blanket draped over the sofa back
K.slab((sx + 0.2, 0.9, sz + 0.28), (sx + 1.3, 1.2, sz + 0.55), K.mat('blanket', 0x6a5a7a, tex='fabric', tile=0.2, rough=0.95), bevel=0.06, col=None)
# coffee table (the projector goes here)
K.slab((-1.9, 0.42, -0.6), (-0.1, 0.5, 0.6), K.mat('table_wood', 0x2a1a14, tex='wood_grain', tile=0.8, rough=0.35, clearcoat=0.4), bevel=0.03)
for dx in (-1.75, -0.25):
    for dz in (-0.45, 0.45):
        K.lathe([(0.05, 0), (0.035, 0.15), (0.05, 0.3), (0.04, 0.42)], (dx, 0, dz), trim, seg=12, col=None)
K.marker('projector_spot', (-1.0, 0.5, 0.0))
# a teapot & two cups
K.lathe([(0, 0), (0.12, 0), (0.16, 0.08), (0.15, 0.16), (0.08, 0.2), (0.03, 0.24), (0, 0.24)], (-0.5, 0.5, 0.35), K.mat('china', 0xf2efe8, rough=0.15, clearcoat=0.6), seg=20, col=None)
for k in range(2):
    K.lathe([(0, 0), (0.04, 0), (0.06, 0.07), (0, 0.07)], (-1.6 + k * 0.3, 0.5, 0.4), K.mat('china', 0xf2efe8), seg=14, col=None)
# tall bookshelf on the right side wall; the projector sits on the top shelf
bx, bz = 6.55, -2.2
K.slab((bx - 0.45, 0, bz - 1.1), (bx + 0.45, 2.6, bz + 1.1), K.mat('shelf_wood', 0x2c1c16, tex='wood_grain', tile=0.8, rough=0.5), bevel=0.03, col='box', dyn='DYN_shelf')
K.marker('shelf_front', (5.7, 0, -2.2))
for row, y in enumerate((0.35, 0.9, 1.45, 2.0)):
    z = bz - 1.0
    k = 0
    row_books = []
    while z < bz + 0.95:
        w = 0.06 + ((k * 7) % 5) * 0.015
        h = 0.32 + ((k * 3) % 4) * 0.05
        row_books.append(K.box((0.3, h, w), (bx - 0.25, y + h / 2, z + w / 2), books[k % len(books)], bevel=0.008, col=None))
        z += w + 0.006
        k += 1
    K.join(row_books, dyn=f'DYN_books{row}')
# the projector (dyn item) on top of the shelf
proj = K.join([
    K.box((0.5, 0.25, 0.38), (0, 0.125, 0), K.mat('proj_body', 0x3a2a22, tex='leather', tile=0.3, rough=0.5), bevel=0.04, col=None),
    K.cyl(0.08, 0.14, (0, 0.13, 0.22), brass, axis='z', seg=16, col=None),
    K.torus(0.12, 0.03, (-0.12, 0.38, 0), brass, axis='z', seg=20, seg2=6),
    K.torus(0.12, 0.03, (0.14, 0.38, 0), brass, axis='z', seg=20, seg2=6),
    K.cyl(0.015, 0.14, (-0.12, 0.25, 0), brass, seg=6, col=None),
    K.cyl(0.015, 0.14, (0.14, 0.25, 0), brass, seg=6, col=None),
], dyn='DYN_projector')
K.origin_bottom(proj)
proj.location = K.B((bx, 2.6, bz))
# grandfather clock on the left wall, pendulum (dyn)
K.slab((-6.95, 0, 1.6), (-6.45, 2.3, 2.3), K.mat('clock_wood', 0x2a1612, tex='wood_grain', tile=0.6, rough=0.4), bevel=0.04)
K.cyl(0.24, 0.04, (-6.42, 1.9, 1.95), K.mat('clock_face', 0xe8dcc0, rough=0.5), axis='x', seg=24, col=None)
K.box((0.02, 0.17, 0.02), (-6.39, 1.96, 1.95), iron, bevel=0, col=None)
K.box((0.02, 0.02, 0.13), (-6.39, 1.9, 2.0), iron, bevel=0, col=None)
pend = K.join([K.cyl(0.012, 0.8, (0, -0.8, 0), brass, seg=6, col=None), K.cyl(0.09, 0.02, (0, -0.85, 0), brass, axis='x', seg=16, col=None)], dyn='DYN_pendulum')
pend.location = K.B((-6.42, 1.55, 1.95))
# window on the back wall (moonlight, rain) right of the fireplace
K.slab((3.2, 1.0, -5.02), (5.6, 2.9, -4.98), moon, bevel=0, col=None, shadow=False)
for (a, b) in [((3.1, 0.95, -5.0), (5.7, 1.05, -4.85)), ((3.1, 2.85, -5.0), (5.7, 2.95, -4.85)), ((3.1, 0.95, -5.0), (3.2, 2.95, -4.85)), ((5.6, 0.95, -5.0), (5.7, 2.95, -4.85)), ((4.36, 1.0, -5.0), (4.44, 2.9, -4.88)), ((3.2, 1.9, -5.0), (5.6, 1.98, -4.88))]:
    K.slab(a, b, trim, bevel=0.01, col=None)
K.slab((3.0, 0.9, -4.98), (5.8, 0.98, -4.6), trim, bevel=0.02)
for i, c in enumerate((0x8a2a4a, 0x2a2a2a)):  # heavy curtains
    x = 2.75 + i * 3.25
    K.slab((x, 0.2, -4.97), (x + 0.5, 3.1, -4.75), K.mat(f'curtain{i}', 0x3a0f22, tex='fabric', tile=0.3, rough=0.85), bevel=0.15, col=None)
K.cyl(0.03, 3.6, (4.4, 3.12, -4.8), brass, axis='x', col=None)
# hamster cage (Klopsi's) and terrarium (Nanami's) on a sideboard by the right wall
K.slab((4.8, 0, 2.2), (6.9, 0.85, 4.4), K.mat('sideboard', 0x2a1a14, tex='wood_grain', tile=0.8, rough=0.4), bevel=0.03)
K.slab((5.0, 0.85, 2.4), (6.7, 0.95, 3.3), K.mat('cage_tray', 0x3a6a8a, tex='plastic', tile=0.5, rough=0.4), bevel=0.02, col=None)
K.slab((5.05, 0.95, 2.45), (6.65, 0.97, 3.25), sawdust, bevel=0, col=None)
for k in range(17):
    x = 5.0 + k * 0.1
    K.cyl(0.006, 0.55, (x, 0.95, 2.4), cage_bar, seg=4, col=None)
    K.cyl(0.006, 0.55, (x, 0.95, 3.3), cage_bar, seg=4, col=None)
for k in range(9):
    z = 2.4 + k * 0.1125
    K.cyl(0.006, 0.55, (5.0, 0.95, z), cage_bar, seg=4, col=None)
    K.cyl(0.006, 0.55, (6.7, 0.95, z), cage_bar, seg=4, col=None)
K.slab((5.0, 1.49, 2.4), (6.7, 1.52, 3.3), cage_bar, bevel=0.005, col=None)
K.col_box((5.0, 0.85, 2.4), (6.7, 1.52, 3.3))
K.torus(0.18, 0.02, (6.3, 1.17, 2.85), K.mat('wheel', 0xe06a2a, rough=0.4), axis='z', seg=24, seg2=6)
K.text('KLOPSI', (5.85, 1.62, 2.4), 0.06, brass, depth=0.01)
# terrarium
K.slab((5.0, 0.85, 3.5), (6.7, 1.45, 4.3), glass, bevel=0.01, col='box', shadow=False)
K.slab((5.02, 0.86, 3.52), (6.68, 0.95, 4.28), sand_red, bevel=0, col=None)
K.sphere(0.18, (5.4, 0.95, 3.9), rock, seg=10, scale=(1.4, 0.6, 1), col=None)
K.sphere(0.12, (6.2, 0.95, 4.0), rock, seg=10, scale=(1.2, 0.8, 1), col=None)
K.cyl(0.08, 0.06, (6.1, 1.47, 3.9), bulb, seg=10, col=None, shadow=False)
K.text('NANAMI', (5.85, 1.52, 3.5), 0.06, brass, depth=0.01)
# projection screen rolled down on the left part of the back wall
K.cyl(0.06, 3.0, (-4.6, 3.15, -4.85), iron, axis='x', col=None)
K.plane((2.8, 1.7), (-4.6, 2.2, -4.84), screen, pitch=90, col=None)
K.marker('screen', (-4.6, 2.2, -4.8))
# plants, candelabra, standing lamp, a raven figurine
K.lathe([(0, 0), (0.22, 0), (0.28, 0.4), (0.3, 0.45), (0, 0.45)], (-6.3, 0, -4.3), K.mat('pot', 0x1a1a1a, rough=0.5), seg=20)
for k in range(8):
    a = k / 8 * math.tau
    K.sphere(0.22, (-6.3 + math.cos(a) * 0.18, 0.7 + (k % 3) * 0.2, -4.3 + math.sin(a) * 0.18), plant, seg=8, scale=(1, 2, 0.4), col=None)
K.lathe([(0, 0), (0.18, 0), (0.05, 0.08), (0.04, 1.4), (0.08, 1.45), (0, 1.45)], (2.6, 0, -4.2), brass, seg=16, col=None)
K.lathe([(0.12, 0), (0.32, 0.0), (0.22, 0.35), (0.1, 0.35)], (2.6, 1.45, -4.2), K.mat('lampshade', 0x5a1a3a, tex='fabric', tile=0.3, rough=0.8, emit=0x3a1020, emit_strength=0.5), seg=20, col=None, cap=False)
K.sphere(0.07, (2.6, 1.6, -4.2), bulb, seg=8, col=None, shadow=False)
K.col_cyl((2.6, 0, -4.2), 0.2, 1.8)
# the attic cord (Eileen pulls it) hangs from the trapdoor
K.tube([(4.0, 3.4, 4.6), (4.0, 2.1, 4.6)], 0.008, K.mat('cord', 0xd8d0c0, rough=0.9))
K.sphere(0.05, (4.0, 2.07, 4.6), brass, seg=10, col=None)
K.marker('cord', (4.0, 0, 4.6))
# wall outlet (behind the sofa), and the plug hidden behind the armchair
K.slab((-6.98, 0.3, 3.6), (-6.94, 0.5, 3.8), K.mat('outlet', 0xe8e4d8, rough=0.4), bevel=0.005, col=None)
K.marker('outlet', (-6.6, 0, 3.7))
K.marker('plug_spot', (-4.6, 0, -4.2))

# ---------------------------------------------------------------- attic
# gable roof along x (one-sided, seen from inside), gable walls
H0, H1 = 3.6, 7.2
for s in (-1, 1):
    K.poly_mesh([(-7.2, H0, s * 5.4), (7.2, H0, s * 5.4), (7.2, H1, 0), (-7.2, H1, 0)], [(3, 2, 1, 0) if s < 0 else (0, 1, 2, 3)], roof_in)
for x in (-7.2, 7.2):
    s = 1 if x < 0 else -1
    K.poly_mesh([(x, H0, -5.4), (x, H0, 5.4), (x, H1, 0)], [(2, 1, 0) if s > 0 else (0, 1, 2)], roof_in)
K.col_box((-7.6, H0, -5.6), (-7.2, H1, 5.6), cam=0)
K.col_box((7.2, H0, -5.6), (7.6, H1, 5.6), cam=0)
K.col_box((-7.4, H0, -5.6), (7.4, H1, -5.2), cam=0)
K.col_box((-7.4, H0, 5.4), (7.4, H1, 5.8), cam=0)
# rafters & ridge beam
K.slab((-7.2, H1 - 0.25, -0.12), (7.2, H1, 0.12), beam, bevel=0.03, col=None)
for x in (-6, -3, 0, 3, 6):
    for s in (-1, 1):
        K.tube([(x, H0 + 0.1, s * 5.2), (x, H1 - 0.2, s * 0.1)], 0.09, beam)
# round window (moon) in the left gable
K.cyl(0.6, 0.05, (7.15, 5.3, 0), moon, axis='x', seg=32, col=None, shadow=False)
K.torus(0.62, 0.06, (7.12, 5.3, 0), trim, axis='x', seg=32, seg2=8)
# hanging bulb
K.tube([(0.5, H1 - 0.2, 0), (0.5, 5.6, 0)], 0.01, K.mat('cord_black', 0x111111, rough=0.8))
K.sphere(0.09, (0.5, 5.5, 0), bulb, seg=12, col=None, shadow=False)
# stairwell railing around the hole (x 3.2..4.8, z 1..5.2)
for (a, b) in [((3.05, H0, 1.0), (3.2, H0 + 0.9, 5.2)), ((4.8, H0, 1.0), (4.95, H0 + 0.9, 5.2))]:
    K.slab(a, b, trim, bevel=0.02)
for z in (1.0, 2.4, 3.8, 5.2):
    for x in (3.12, 4.88):
        K.cyl(0.035, 0.9, (x, H0, z), trim, seg=8, col=None)
# trapdoor (dyn door) covering the hole at attic floor level, folding ladder (dyn)
K.slab((3.22, H0 - 0.06, 1.02), (4.78, H0 + 0.02, 5.18), K.mat('trapdoor', 0x5a3e2a, tex='wood_planks', tile=0.8, rough=0.7), bevel=0.02, dyn='DYN_trapdoor')
lad = []
for s in (-1, 1):
    lad.append(K.tube([(4.0 + s * 0.6, 0.0, 5.2), (4.0 + s * 0.6, H0, 1.0)], 0.04, trim))
for k in range(1, 9):
    t = k / 9
    lad.append(K.cyl(0.03, 1.2, (4.0, H0 * t, 5.2 - 4.2 * t), trim, axis='x', seg=8, col=None))
ladder = K.join(lad, dyn='DYN_ladder')
# attic clutter: boxes (low ones to jump over), a trunk, a dress form, a rocking horse, cobwebs
def cbox(c, s, yaw=0.0, label=None, col='box'):
    o = K.box(s, (c[0], s[1] / 2 + H0, c[2]), cardboard, bevel=0.02, yaw=yaw, col=col)
    K.box((s[0] + 0.01, 0.01, 0.12), (c[0], s[1] + H0 + 0.004, c[2]), tape, bevel=0, yaw=yaw, col=None)
    if label:
        K.text(label, (c[0], H0 + s[1] * 0.55, c[2] + s[2] / 2 + 0.006), 0.07, K.mat('marker_pen', 0x111111, rough=0.8), yaw=yaw, depth=0.005)
    return o
cbox((-5.6, 0, -3.8), (1.0, 0.8, 0.9), 0.1, 'XMAS')
cbox((-5.5, 0, -2.6), (0.9, 0.6, 0.8), -0.1)
cbox((-4.3, 0, -3.9), (0.8, 1.2, 0.8), 0.05, 'PHOTOS')
cbox((-1.6, 0, -1.2), (2.4, 0.55, 0.7), 0.0, 'GAMES')       # jump over these
cbox((0.8, 0, 1.6), (2.6, 0.7, 0.7), 0.0, 'BOOKS')
cbox((5.8, 0, -3.8), (1.0, 0.9, 1.0), 0.3, 'HALLOWEEN')
cbox((6.0, 0, -2.5), (0.8, 0.5, 0.7), -0.2)
K.slab((-6.6, H0, 2.6), (-4.8, H0 + 0.7, 3.6), K.mat('trunk', 0x3a2418, tex='leather', tile=0.4, rough=0.6), bevel=0.05)
for x in (-6.4, -5.0):
    K.slab((x, H0, 2.58), (x + 0.12, H0 + 0.72, 3.62), brass, bevel=0.01, col=None)
K.lathe([(0, 0), (0.25, 0), (0.03, 0.08), (0.03, 0.9), (0.2, 0.95), (0.25, 1.2), (0.2, 1.4), (0.25, 1.6), (0.12, 1.75), (0, 1.8)], (-2.8, H0, -4.0), K.mat('dressform', 0x1a1a1a, tex='fabric', tile=0.3, rough=0.7), seg=20)
K.box((0.25, 0.5, 1.1), (2.0, H0 + 0.6, -3.6), K.mat('horse', 0xe8e0d0, rough=0.6), bevel=0.1, col='box')
K.tube([(2.0, H0, -4.3), (2.0, H0 + 0.1, -3.6), (2.0, H0, -2.9)], 0.04, K.mat('rocker', 0x8a2a2a, rough=0.5))
for (p, s) in (((-7.0, 6.2, -4.6), 0.9), ((6.9, 6.1, 4.4), 0.7), ((0.0, 6.9, -0.4), 0.6)):
    K.plane((s, s), p, K.mat('cobweb', 0xeeeeee, alpha=0.18, rough=1), pitch=60, col=None)
# THE box: "DO NOT OPEN, NICO" (breakable dyn), the reel inside (dyn item)
K.box((0.9, 0.7, 0.8), (-3.2, H0 + 0.35, 3.6), cardboard, bevel=0.02, dyn='DYN_box_nico')
K.text('DO NOT OPEN', (-3.2, H0 + 0.48, 4.006), 0.09, K.mat('marker_red', 0xb01818, rough=0.8), depth=0.005, dyn='DYN_box_label1')
K.text('— NICO', (-3.2, H0 + 0.34, 4.006), 0.08, K.mat('marker_red', 0xb01818), depth=0.005, dyn='DYN_box_label2')
reel = K.join([
    K.cyl(0.28, 0.06, (0, 0, 0), K.mat('reel_metal', 0x9aa0aa, rough=0.25, metal=1.0), axis='z', seg=32, col=None),
    K.torus(0.24, 0.04, (0, 0, 0), K.mat('film', 0x1a1410, rough=0.4, emit=0xffb040, emit_strength=0.3), axis='z', seg=32, seg2=6),
], dyn='DYN_reel')
reel.location = K.B((-3.2, H0 + 0.35, 3.6))

# ---------------------------------------------------------------- spawns & markers
K.marker('spawn_nico', (-5.5, H0, -0.5), yaw=math.pi / 2)
K.marker('spawn_eileen', (-3.0, 0, 0.8), yaw=0)
K.marker('cam_intro', (0, 1.6, 5.0))

K.finish('house', ao_distance=1.2, ao_edge=0.8, chunk=20)

if '--preview' in sys.argv:
    K.render('house', [((0.5, 2.0, 7.5), (0, 1.2, -2)), ((-1, 5.8, 6.0), (0, 4.5, -2)), ((3.5, 1.2, 2.0), (6.5, 1.4, -2.5))], res=(960, 540), samples=28, sun=(30, 140), world=0.15, sky=(0.2, 0.25, 0.45), strength=0.8)

"""Chapter 1 — "Footlong": the sandwich shop, at ×10 scale (the heroes are tiny).

Run:  <blender python> duo/tools/blender/subway.py [--preview]
Layout (game coords, metres; floor y = 0, the start camera looks towards -z):
  customer area z > -7: entrance (x 30, z 38), table + chair (x -10, z 18..30), soda station (x -52..-28, z -3..9)
  front counter x -42..36, z -15..-7, top 9.5: bread (x -42..-32), knife & cheese (-32..-18),
     topping bins (-18..6), sandwich assembly (8..24), register (26..34)
  staff area z < -15 (floor is "lava"): back counter x -50..48, z -42..-30, oven x 16..34, cup stairs + zipline at x 40..46
  menu boards on the back wall (z -44.5) at y 19..29
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402

K.reset()

# ---------------------------------------------------------------- materials
GREEN = 0x16683c
YELLOW = 0xf5c518
tile = K.mat('floor_tiles', 0xcfc7b6, tex='tiles_large', tile=6, rough=0.45, normal=0.5)
grout_dark = K.mat('floor_dark', 0x4a4038, tex='tiles_large', tile=6, rough=0.5)
wall_plaster = K.mat('wall_plaster', 0xe9e1cf, tex='plaster', tile=8, rough=0.85)
wall_green = K.mat('wall_green', GREEN, tex='plaster', tile=8, rough=0.8)
panel_wood = K.mat('panel_wood', 0x9a6a44, tex='wood_planks', tile=6, rough=0.55)
counter_wood = K.mat('counter_wood', 0x7a4f30, tex='wood_grain', tile=5, rough=0.5)
counter_top = K.mat('counter_top', 0x2d2a2a, tex='marble', tile=8, rough=0.25, clearcoat=0.4)
steel = K.mat('steel', 0xc9cdd4, tex='metal', tile=3, rough=0.28, metal=1.0)
steel_dark = K.mat('steel_dark', 0x6a6f78, tex='metal', tile=3, rough=0.35, metal=1.0)
glass = K.mat('glass', 0xdff2ff, rough=0.05, alpha=0.22, transmission=0.0)
black_plastic = K.mat('black_plastic', 0x1c1c20, tex='plastic', tile=2, rough=0.35)
white_plastic = K.mat('white_plastic', 0xf1f1ee, tex='plastic', tile=2, rough=0.3)
red_plastic = K.mat('red_plastic', 0xc8282c, tex='plastic', tile=2, rough=0.3, clearcoat=0.5)
green_plastic = K.mat('green_plastic', GREEN, tex='plastic', tile=2, rough=0.35)
yellow_plastic = K.mat('yellow_plastic', YELLOW, tex='plastic', tile=2, rough=0.35)
paper = K.mat('paper', 0xf4efe2, tex='paper', tile=3, rough=0.8)
napkin = K.mat('napkin', 0xf7f5ee, tex='fabric', tile=1.5, rough=0.9)
cardboard = K.mat('cardboard', 0xb88a55, tex='cardboard', tile=3, rough=0.85)
crust = K.mat('crust', 0xc98a3c, tex='bread_crust', tile=2, rough=0.7)
crumb = K.mat('crumb', 0xf0dcae, tex='bread_crumb', tile=1.2, rough=0.9)
cheese = K.mat('cheese', 0xf2c23a, tex='cheese', tile=2, rough=0.5)
lettuce = K.mat('lettuce', 0x5aa63a, tex='lettuce', tile=2.5, rough=0.6)
tomato = K.mat('tomato', 0xd8352a, tex='noise', tile=2, rough=0.35, clearcoat=0.6)
tomato_in = K.mat('tomato_in', 0xf26a4e, tex='seeds', tile=1.5, rough=0.5)
cucumber = K.mat('cucumber', 0x2f6e2a, tex='noise', tile=2, rough=0.4)
cucumber_in = K.mat('cucumber_in', 0xcde39a, tex='seeds', tile=1.2, rough=0.5)
onion = K.mat('onion', 0xe9d8e8, tex='noise', tile=2, rough=0.4)
pepper = K.mat('pepper', 0x3f8f2e, tex='noise', tile=2, rough=0.3, clearcoat=0.6)
olive = K.mat('olive', 0x1d1a1e, tex='noise', tile=1, rough=0.25, clearcoat=0.7)
pimento = K.mat('pimento', 0xd2302a, rough=0.4)
pickle = K.mat('pickle', 0x5d8a2a, tex='noise', tile=1, rough=0.45)
jalapeno = K.mat('jalapeno', 0x2e7d1f, tex='noise', tile=1, rough=0.3, clearcoat=0.6)
meat = K.mat('meat', 0xc97a7a, tex='meat', tile=2, rough=0.55)
salami = K.mat('salami', 0x9e2f2f, tex='meat', tile=1.5, rough=0.5)
ice = K.mat('ice', 0xd8f0ff, tex='ice', tile=2, rough=0.08, alpha=0.75)
soda_mat = K.mat('soda', 0x3a1c10, rough=0.1, alpha=0.85)
rubber = K.mat('rubber', 0x2a2a2e, tex='noise', tile=1, rough=0.8)
lamp = K.lamp_glow('lamp_warm', 0xffe2b0, 4.0)
sign_glow = K.mat('sign_glow', 0xfff6d8, emit=0xfff1c8, emit_strength=2.2, rough=0.4)
board_green = K.mat('board_green', 0x0e4f2c, emit=0x0b3a20, emit_strength=0.6, rough=0.5)
heat = K.mat('heat_coil', 0x5a1a10, emit=0xff4a1a, emit_strength=0.4, rough=0.5)
plant_leaf = K.mat('plant_leaf', 0x3f7d3a, tex='leaves', tile=2, rough=0.6)
pot = K.mat('pot', 0x2b2b30, tex='concrete', tile=2, rough=0.7)
window_light = K.mat('window_light', 0xe8f4ff, emit=0xd6ecff, emit_strength=1.6, rough=0.2)
coin = K.mat('coin', 0xc8a24a, rough=0.25, metal=1.0)
choc = K.mat('choc', 0x4a2a18, tex='noise', tile=1, rough=0.6)
cookie_mat = K.mat('cookie', 0xc79a5a, tex='bread_crust', tile=1.5, rough=0.8)

COUNTER_TOP = 9.5

# ---------------------------------------------------------------- room shell
K.slab((-56, -1, -46), (56, 0, 46), tile, bevel=0.0)
# checker border strip near the counter, like real shops
for i in range(-27, 18):
    if i % 2 == 0:
        K.slab((i * 2, 0, -7), (i * 2 + 2, 0.02, -5), grout_dark, bevel=0, col=None)
# walls: wood wainscot below, plaster/green above
for (mn, mx) in [((-56, 0, -46), (56, 30, -44.6)), ((-56, 0, 44.6), (56, 30, 46)), ((-56, 0, -46), (-54.6, 30, 46)), ((54.6, 0, -46), (56, 30, 46))]:
    K.slab(mn, mx, wall_plaster, bevel=0)
K.slab((-54.6, 0, 44.2), (54.6, 9, 44.6), panel_wood, bevel=0.05, col=None)
K.slab((-54.6, 0, -44.6), (-54.2, 9, 44.6), panel_wood, bevel=0.05, col=None)
K.slab((54.2, 0, -44.6), (54.6, 9, 44.6), panel_wood, bevel=0.05, col=None)
K.slab((-54.6, 18, -44.6), (54.6, 30, -44.2), wall_green, bevel=0, col=None)
# dado rail
for z in (44.1,):
    K.slab((-54.6, 9, z), (54.6, 9.5, z + 0.5), counter_wood, bevel=0.1, col=None)
# ceiling with recessed lights
K.slab((-56, 30, -46), (56, 31, 46), wall_plaster, bevel=0, col=None)
for x in range(-45, 50, 15):
    for z in range(-35, 45, 15):
        K.cyl(1.4, 0.3, (x, 29.7, z), lamp, seg=24, col=None, shadow=False)
        K.torus(1.45, 0.12, (x, 29.75, z), steel, seg=24, seg2=6)

# front windows (bright daylight panes) and the entrance door on the +z wall
for x in (-40, -22, -4, 14):
    K.slab((x, 10, 44.0), (x + 14, 27, 44.4), window_light, bevel=0, col=None, shadow=False)
    K.slab((x - 0.4, 9.6, 43.8), (x + 14.4, 10.2, 44.6), counter_wood, bevel=0.05, col=None)
    K.slab((x - 0.4, 27, 43.8), (x + 14.4, 27.6, 44.6), counter_wood, bevel=0.05, col=None)
    K.slab((x + 6.8, 10, 43.9), (x + 7.2, 27, 44.4), counter_wood, bevel=0.03, col=None)
# door (glass with frame, push bar) at x 30..42
K.slab((30, 0, 43.9), (42, 24, 44.5), window_light, bevel=0, col=None, shadow=False)
for (a, b) in [((29.4, 0, 43.6), (30, 24.6, 44.6)), ((42, 0, 43.6), (42.6, 24.6, 44.6)), ((29.4, 24, 43.6), (42.6, 24.6, 44.6)), ((35.8, 0, 43.6), (36.2, 24, 44.6))]:
    K.slab(a, b, steel_dark, bevel=0.05, col=None)
K.cyl(0.25, 4.6, (33, 11, 43.2), steel, axis='x', col=None)
K.cyl(0.25, 4.6, (39, 11, 43.2), steel, axis='x', col=None)
K.text('OPEN', (33, 20, 43.4), 1.6, K.mat('neon_red', 0xff4040, emit=0xff3030, emit_strength=3), yaw=math.pi, depth=0.1)
# giant door mat
K.slab((26, 0, 30), (46, 0.25, 42), K.mat('mat', 0x2f2f33, tex='carpet', tile=1.5, rough=0.95), bevel=0.15, col=None)
K.text('WELCOME', (36, 0.3, 36), 2.4, K.mat('mat_text', 0xbcb59a, rough=0.9), depth=0.08, upright=False)

# ---------------------------------------------------------------- AREA 1: customer floor, table + chair
TX, TZ = -10, 18
K.cyl(3.6, 0.4, (TX, 0, TZ), steel_dark, seg=40)                       # table foot
K.cyl(0.9, 6.4, (TX, 0.4, TZ), steel, seg=24)                          # pedestal
K.slab((TX - 4.8, 6.8, TZ - 4.8), (TX + 4.8, 7.4, TZ + 4.8), K.mat('table_top', 0xe8e2d6, tex='marble', tile=6, rough=0.2, clearcoat=0.5), bevel=0.25)
K.slab((TX - 4.9, 6.55, TZ - 4.9), (TX + 4.9, 6.85, TZ + 4.9), steel_dark, bevel=0.08, col=None)
# chair (faces the table): seat 4.0, backrest on the +z side
CX, CZ = -10, 28
for dx in (-1.8, 1.8):
    for dz in (-1.8, 1.8):
        K.cyl(0.25, 3.6, (CX + dx, 0, CZ + dz), black_plastic, seg=12)
K.slab((CX - 2.3, 3.55, CZ - 2.3), (CX + 2.3, 4.0, CZ + 2.3), K.mat('seat', 0x1d5a33, tex='leather', tile=2, rough=0.5), bevel=0.2)
K.slab((CX - 2.3, 4.0, CZ + 1.9), (CX + 2.3, 9.5, CZ + 2.4), K.mat('seat', 0x1d5a33), bevel=0.25)
K.marker('chair_seat', (CX, 4.0, CZ))
# a second table with two chairs further right (set dressing, climbable)
T2X, T2Z = 12, 14
K.cyl(3.6, 0.4, (T2X, 0, T2Z), steel_dark, seg=40)
K.cyl(0.9, 6.4, (T2X, 0.4, T2Z), steel, seg=24)
K.slab((T2X - 4.8, 6.8, T2Z - 4.8), (T2X + 4.8, 7.4, T2Z + 4.8), K.mat('table_top', 0xe8e2d6), bevel=0.25)
for (cx2, cz2, back) in ((T2X, T2Z + 9, 1), (T2X, T2Z - 9, -1)):
    for dx in (-1.8, 1.8):
        for dz in (-1.8, 1.8):
            K.cyl(0.25, 3.6, (cx2 + dx, 0, cz2 + dz), black_plastic, seg=12)
    K.slab((cx2 - 2.3, 3.55, cz2 - 2.3), (cx2 + 2.3, 4.0, cz2 + 2.3), K.mat('seat', 0x1d5a33), bevel=0.2)
    K.slab((cx2 - 2.3, 4.0, cz2 + back * 1.9 - (0.5 if back > 0 else 0)), (cx2 + 2.3, 9.5, cz2 + back * 1.9 + (0 if back > 0 else 0.5)), K.mat('seat', 0x1d5a33), bevel=0.25)
# a paper cup lying on the second table, a cookie half eaten
K.lathe([(0, 0), (1.3, 0), (1.6, 3.6), (1.7, 3.8), (0, 3.8)], (T2X + 1.5, 7.4, T2Z), K.mat('cup_paper', 0xf3f0e6, tex='paper', tile=2, rough=0.6), seg=24)
K.cyl(1.6, 0.35, (T2X - 2.0, 7.4, T2Z + 2.0), cookie_mat, seg=28)
for k in range(6):
    K.sphere(0.22, (T2X - 2.0 + math.cos(k) * 0.9, 7.8, T2Z + 2.0 + math.sin(k) * 0.9), choc, seg=8, col=None)
# condiments on the table: salt shaker (step), napkin dispenser (zipline start), straws cup
K.lathe([(0, 0), (0.95, 0), (1.0, 0.1), (1.0, 1.6), (0.8, 1.85), (0.5, 2.0), (0, 2.0)], (TX - 2.6, 7.4, TZ - 2.0), K.mat('salt_glass', 0xe8f4f8, rough=0.05, alpha=0.6), seg=28)
K.lathe([(0, 0), (0.85, 0), (0.85, 0.12), (0, 0.12)], (TX - 2.6, 9.4, TZ - 2.0), steel, seg=28, col=None)
K.sphere(0.06, (TX - 2.3, 9.55, TZ - 2.0), steel, col=None)
# napkin dispenser: steel box with napkins poking out of the front slot
K.slab((TX + 0.2, 7.4, TZ - 3.6), (TX + 3.8, 11.4, TZ - 1.2), steel, bevel=0.15)
K.slab((TX + 0.6, 8.0, TZ - 1.25), (TX + 3.4, 10.4, TZ - 1.15), K.mat('dispenser_window', 0x2a2a2e, rough=0.1), bevel=0.02, col=None)
K.text('NAPKINS', (TX + 2.0, 10.9, TZ - 1.13), 0.45, white_plastic, depth=0.04)
K.marker('napkin_pull', (TX + 2.0, 7.4, TZ - 0.6))
K.marker('zip_start', (TX + 2.0, 11.4, TZ - 2.4))
# fallen straw on the floor, coin, receipt, crumbs, ice cubes (the floor tells a story)
K.cyl(0.5, 18, (8, 0.5, 26), K.mat('straw', 0xf6f2ea, tex='plastic', tile=1, rough=0.3), axis='x', seg=16, col='box')
for i in range(6):
    K.slab((7 + i * 3, 0.95, 25.6), (8.2 + i * 3, 1.0, 26.4), green_plastic, bevel=0, col=None)  # stripes
K.cyl(1.4, 0.18, (22, 0, 12), coin, seg=40)
K.text('1', (22, 0.2, 12), 0.9, K.mat('coin_dark', 0x8a6a2a, metal=1, rough=0.3), depth=0.05, upright=False)
K.plane((3.2, 7), (-22, 0.03, 30), paper, yaw=0.3)
for j, (x, z) in enumerate([(-18, 8), (-14, 4), (2, 10), (-4, 34), (10, 2)]):
    K.sphere(0.35 + 0.1 * (j % 3), (x, 0.25, z), crust, seg=10, scale=(1.2, 0.7, 1), col=None)
for (x, z, r) in [(20, 30, 0.3), (24, 26, 0.9), (17, 34, 1.7)]:
    K.box((1.6, 1.6, 1.6), (x, 0.8, z), ice, bevel=0.3, yaw=r, col='box')
# "caution wet floor" sign: an A-frame (with ramp colliders on both faces)
wf = K.mat('wetfloor', YELLOW, tex='plastic', tile=2, rough=0.35)
K.poly_mesh([(-30, 0, 20), (-24, 0, 20), (-24, 0, 26), (-30, 0, 26), (-30, 7, 23), (-24, 7, 23)], [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)], wf)
K.col_ramp((-30, 0, 20), (-24, 7, 23), axis='z', up=1)
K.col_ramp((-30, 0, 23), (-24, 7, 26), axis='z', up=-1)
for (z, yaw, tilt) in ((21.45, 0.0, 0.405), (24.55, math.pi, 0.405)):
    t1 = K.text('CAUTION', (-27, 4.6, z), 0.62, black_plastic, yaw=yaw, depth=0.04)
    t2 = K.text('WET FLOOR', (-27, 3.7, z + (0.45 if yaw == 0 else -0.45)), 0.5, black_plastic, yaw=yaw, depth=0.04)
    for t in (t1, t2):
        t.rotation_euler = (t.rotation_euler[0] - tilt if yaw == 0 else t.rotation_euler[0] - tilt, t.rotation_euler[1], t.rotation_euler[2])
    K.extrude([(-28.2, z - 0.01), (-25.8, z - 0.01), (-27, z + 0.01)], 5.5, 0.06, black_plastic, bevel=0.0, col=None)
# plants in the corners
for (x, z) in ((-50, 40), (50, 20), (-50, -2)):
    K.lathe([(0, 0), (2.2, 0), (2.8, 4.5), (3.0, 4.8), (0, 4.8)], (x, 0, z), pot, seg=24)
    for k in range(9):
        a = k / 9 * math.tau
        K.sphere(1.6, (x + math.cos(a) * 1.8, 7 + (k % 3) * 1.4, z + math.sin(a) * 1.8), plant_leaf, seg=10, scale=(1, 2.2, 0.5), col=None)
# trash station with tray top next to the entrance
K.slab((44, 0, 10), (52, 12, 18), K.mat('trash_wood', 0x6b4a32, tex='wood_planks', tile=4, rough=0.6), bevel=0.3)
K.slab((45, 8, 9.8), (51, 10.5, 10.05), black_plastic, bevel=0.05, col=None)
K.text('THANK YOU', (48, 6, 9.9), 0.8, white_plastic, depth=0.04)

# pendant lamps over the tables (cable, shade, warm bulb)
shade = K.mat('shade', 0x1d5a33, rough=0.4, metal=0.3)
for (x, z) in ((TX, TZ), (12, 14)):
    K.tube([(x, 30, z), (x, 21.5, z)], 0.08, black_plastic)
    K.lathe([(0.2, 2.6), (0.6, 2.6), (1.4, 1.6), (2.8, 0.2), (2.9, 0.0), (0, 0.0)], (x, 18.9, z), shade, seg=28, col=None, cap=False)
    K.sphere(0.8, (x, 19.2, z), lamp, seg=16, col=None, shadow=False)
# framed photos & posters on the side walls
frame = K.mat('frame', 0x1c1c1c, tex='wood_grain', tile=1, rough=0.5)
for i, (z, c) in enumerate(((30, 0xd88a3a), (14, 0x4a8ad0), (-2, 0xc84a5a))):
    K.slab((-54.2, 13, z - 3.5), (-53.9, 20, z + 3.5), frame, bevel=0.1, col=None)
    K.slab((-53.95, 13.6, z - 2.9), (-53.85, 19.4, z + 2.9), K.mat(f'poster{i}', c, tex='paper', tile=3, rough=0.7), bevel=0, col=None)
    K.sphere(1.2, (-53.8, 17.2, z + 0.8 - i), K.mat(f'poster_sun{i}', 0xfff2c0, rough=0.6), seg=12, scale=(0.1, 1, 1), col=None)
K.slab((53.9, 12, -2), (54.2, 24, 22), frame, bevel=0.12, col=None)
K.slab((53.85, 12.6, -1.4), (53.95, 23.4, 21.4), K.mat('chalk', 0x1d2a22, tex='concrete', tile=4, rough=0.9), bevel=0, col=None)
for k, line in enumerate(['TODAY:', 'MAKE IT', 'A FOOTLONG', '♥']):
    K.text(line, (53.8, 21.5 - k * 2.4, 10), 1.3, K.mat('chalk_text', 0xeeeedd, rough=0.9), yaw=-math.pi / 2, depth=0.02)

# the napkin pack (crate) the player pushes: a dyn piece
crate = K.box((2.6, 1.8, 2.6), (-1.5 + 0, 0.9, CZ), napkin, bevel=0.2, dyn='DYN_napkin_pack')
K.slab((-2.85, 0.6, CZ - 1.31), (-0.15, 1.2, CZ - 1.29), green_plastic, bevel=0, dyn='DYN_napkin_band')  # band print
# the napkin that becomes a ramp (stowed, unfolds when Eileen pulls it)
K.poly_mesh([(TX - 1.5, 4.0, 26.0), (TX + 1.5, 4.0, 26.0), (TX + 1.5, 7.4, 22.6), (TX - 1.5, 7.4, 22.6)], [(0, 1, 2, 3)], napkin, dyn='DYN_napkin_ramp')

# zipline anchor: a paper pennant string from the dispenser to the soda station
for i in range(12):
    t = i / 11
    x = (TX + 2.0) + ((-38) - (TX + 2.0)) * t
    z = (TZ - 2.4) + (5 - (TZ - 2.4)) * t
    y = 13.4 + (11.45 - 13.4) * t - math.sin(t * math.pi) * 0.8
    K.poly_mesh([(x - 0.5, y, z), (x + 0.5, y, z), (x, y - 1.4, z)], [(0, 1, 2)], yellow_plastic if i % 2 else green_plastic)

# ---------------------------------------------------------------- AREA 2: soda station (x -52..-28, z -3..9)
K.slab((-53, 0, -3), (-28, 9.0, 9), K.mat('cabinet', 0x2e5d3f, tex='wood_planks', tile=4, rough=0.6), bevel=0.2)
K.slab((-53.3, 9.0, -3.3), (-27.7, COUNTER_TOP, 9.3), counter_top, bevel=0.15)
for x in range(-50, -28, 6):  # cabinet doors with handles
    K.slab((x, 1, 9.0), (x + 5, 8, 9.15), K.mat('cab_door', 0x2a5538, tex='wood_grain', tile=3, rough=0.55), bevel=0.08, col=None)
    K.cyl(0.12, 2.0, (x + 4.2, 4.5, 9.35), steel, axis='y', col=None)
# the soda machine
K.slab((-49, COUNTER_TOP, -3), (-33, 19.5, 2), black_plastic, bevel=0.35)
K.slab((-48.6, 14.5, 1.95), (-33.4, 19.0, 2.25), K.mat('soda_panel', 0xffffff, emit=0xe6f5ff, emit_strength=1.4, rough=0.3), bevel=0.05, col=None)
K.text('COLD DRINKS', (-41, 17.8, 2.3), 0.9, red_plastic, depth=0.06)
for i, c in enumerate([0xc8282c, 0x2a62c8, 0xf0a020, 0x40a040, 0x8a3ac0, 0x202020]):
    x = -47.5 + i * 2.6
    K.slab((x - 0.9, 15.2, 2.2), (x + 0.9, 17.0, 2.35), K.mat(f'flavour{i}', c, rough=0.3, emit=c, emit_strength=0.5), bevel=0.05, col=None)
    K.cyl(0.35, 1.0, (x, 13.0, 1.2), steel, seg=12, col=None)                  # nozzle
    K.slab((x - 0.6, 11.5, 1.6), (x + 0.6, 14.4, 2.1), steel_dark, bevel=0.1, col=None)  # lever paddle
# drip tray
K.slab((-49, COUNTER_TOP, 2), (-33, 9.8, 4.4), K.mat('drip', 0x3a3d44, tex='diamond_plate', tile=1.2, rough=0.3, metal=1), bevel=0.1)
# the nozzle the fizz comes out of
K.marker('fizz_nozzle', (-40.3, COUNTER_TOP, 3.0))
# fizz buttons (dyn: the game makes them timed buttons)
K.cyl(0.9, 0.3, (-46, 9.8, 3.2), red_plastic, seg=24, dyn='DYN_fizz_btn_a')
K.cyl(0.9, 0.3, (-36, 19.5, -0.5), red_plastic, seg=24, dyn='DYN_fizz_btn_b')
# cups (stacked towers), lids, straws box
for (x, z, n) in ((-31, 6, 5), (-31, 2.5, 3)):
    for k in range(n):
        K.lathe([(0, 0), (1.1, 0), (1.35, 1.6), (1.45, 1.75), (1.38, 1.8), (0, 1.8)], (x, COUNTER_TOP + k * 1.1, z), white_plastic, seg=28, col=None)
    K.col_cyl((x, COUNTER_TOP, z), 1.4, n * 1.1 + 0.7)
K.slab((-52, COUNTER_TOP, 4.5), (-49.5, 12.5, 8.5), cardboard, bevel=0.1)
for k in range(7):
    K.cyl(0.18, 5, (-51.6 + k * 0.32, COUNTER_TOP + 2.6, 6.5), K.mat('straw', 0xf6f2ea), seg=8, col=None)
# ice machine lid, a spilled cup on its side
K.lathe([(0, 0), (1.3, 0), (1.6, 2.2), (1.7, 2.4), (0, 2.4)], (-33, 9.5, 7.5), red_plastic, seg=24, col='cyl')
# the straw that becomes a bridge to the front counter (lies on the machine roof until knocked down)
K.cyl(0.55, 10, (-38, 20.1, -1.0), K.mat('straw_big', 0xf6f2ea, tex='plastic', tile=1, rough=0.3), axis='z', seg=18, dyn='DYN_straw_bridge')
K.marker('straw_lever', (-38, 19.5, 0.8))
K.marker('straw_bridge_dest', (-32, COUNTER_TOP + 0.5, -5.0))

# ---------------------------------------------------------------- the front counter (x -42..36, z -15..-7)
cf = K.mat('counter_front', 0x5e3b22, tex='wood_planks', tile=5, rough=0.55)
K.slab((-42, 0, -15), (-18, 8.9, -7), cf, bevel=0.25, col=None)
K.slab((-18, 0, -15), (6, 7.9, -7), cf, bevel=0.1, col=None)
K.slab((6, 0, -15), (36, 8.9, -7), cf, bevel=0.25, col=None)
K.slab((-18, 7.9, -7.4), (6, 8.9, -7), cf, bevel=0.1, col=None)  # front lip under the glass
K.slab((-42.2, 0, -7.2), (36.2, 1.2, -6.8), black_plastic, bevel=0.1, col=None)  # kick plate
PANEL_WORDS = ['FRESH', 'EAT', 'BREAD', 'DAILY', 'SUBS', 'BAKED', 'HERE', 'YUM', 'LOVE', 'MORE']
for i, x in enumerate(range(-40, 36, 8)):   # yellow / green front panels with lettering
    green = (x // 8) % 2
    K.slab((x, 2, -6.95), (x + 7, 8, -6.75), green_plastic if green else yellow_plastic, bevel=0.1, col=None)
    K.text(PANEL_WORDS[i % len(PANEL_WORDS)], (x + 3.5, 5.0, -6.72), 1.0, yellow_plastic if green else green_plastic, depth=0.05)
# counter body colliders: solid up to the top except the bins zone (x -18..6) which is lower
K.col_box((-42, 0, -15), (-18, COUNTER_TOP, -7))
K.col_box((6, 0, -15), (36, COUNTER_TOP, -7))
K.col_box((-18, 0, -15), (6, 8.2, -7))
K.slab((-42.3, 8.9, -15.3), (-18, COUNTER_TOP, -6.7), counter_top, bevel=0.12, col=None)
K.slab((6, 8.9, -15.3), (36.3, COUNTER_TOP, -6.7), counter_top, bevel=0.12, col=None)

# AREA 3: bread station + cheese (x -42..-18)
K.slab((-41.5, COUNTER_TOP, -14.5), (-31, 9.9, -7.5), K.mat('board', 0xb07a48, tex='wood_grain', tile=4, rough=0.6), bevel=0.15)
for (z, y) in ((-12.6, 0), (-9.6, 0)):
    K.cyl(1.25, 9.5, (-36.2, 9.9 + 1.25 + y, z), crust, axis='x', seg=28)
    for k in range(5):
        K.torus(0.9, 0.12, (-39.8 + k * 1.8, 9.9 + 2.35 + y, z), K.mat('crust_score', 0xa86a28, rough=0.7), axis='y', seg=14, seg2=5)
K.cyl(1.25, 9.5, (-36.2, 9.9 + 1.25 + 2.3, -11.1), crust, axis='x', seg=28)
K.marker('bread_top', (-36.2, 9.9 + 4.8, -11.1))
# the sawing bread knife: blade (dyn, moves) + handle
knife = K.join([
    *[K.box((0.4, 0.3, 0.4), (-30.2, 9.62, -15 + k * 0.95), steel, bevel=0.02, yaw=0.785, col=None) for k in range(10)],
    K.slab((-30.5, 9.6, -15.5), (-29.9, 11.8, -5.5), steel, bevel=0.05, col=None),
    K.slab((-30.5, 11.6, -5.5), (-29.7, 12.2, -1.0), K.mat('knife_handle', 0x1a1a1a, tex='wood_grain', tile=1, rough=0.4), bevel=0.15, col=None),
], dyn='DYN_knife')
# glove box (breakable) blocks the counter path
gb = [K.box((5.5, 4.2, 7.0), (-25.5, COUNTER_TOP + 2.1, -11), K.mat('glove_box', 0x2a64b0, tex='cardboard', tile=3, rough=0.7), bevel=0.2, col=None)]
gb.append(K.slab((-27.2, COUNTER_TOP + 4.15, -12.8), (-23.8, COUNTER_TOP + 4.25, -9.2), K.mat('glove_slot', 0x14325a, rough=0.8), bevel=0.05, col=None))
for k in range(5):
    gb.append(K.sphere(0.55, (-26.6 + k * 0.55, COUNTER_TOP + 4.5 + (k % 2) * 0.25, -11 + (k - 2) * 0.5), K.mat('glove', 0xdfe8f5, tex='plastic', tile=1, rough=0.35, alpha=0.9), seg=10, scale=(1, 0.7, 1.3), col=None))
gb.append(K.text('GLOVES', (-25.5, COUNTER_TOP + 2.8, -7.47), 0.9, K.mat('print_white', 0xffffff, rough=0.6), depth=0.03, col=None))
gb.append(K.text('100 PCS  ·  SIZE M', (-25.5, COUNTER_TOP + 1.7, -7.47), 0.35, K.mat('print_white', 0xffffff), depth=0.02, col=None))
K.join(gb, dyn='DYN_glove_box')
# cheese: a tray of triangles + the one to carry
K.slab((-23.5, COUNTER_TOP, -14.5), (-18.5, 9.8, -8.0), steel, bevel=0.1)
for k in range(4):
    K.extrude([(-23 + k * 1.2, -14), (-21.6 + k * 1.2, -14), (-23 + k * 1.2, -12.2)], 9.8 + k * 0.25, 0.25, cheese, bevel=0.03, col=None)
cheese_item = K.extrude([(-1.1, 0.9), (1.1, 0.9), (0, -1.1)], 0, 0.6, cheese, bevel=0.06, col=None, dyn='DYN_cheese')
K.origin_bottom(cheese_item)
cheese_item.location = K.B((-21, 9.8, -10))
K.marker('cheese_spot', (-21, 9.8, -10))
# meat trays (decor)
for k in range(3):
    K.cyl(1.1, 0.25, (-27.5 + k * 0.3, 9.9 + k * 0.26, -14.0 + k * 0.4), salami, seg=24, col=None)

# AREA 4: topping bins (x -18..6, z -14.5..-8.5), pit floor at 8.2
BINS = [('lettuce', lettuce), ('tomato', tomato_in), ('cucumber', cucumber_in), ('onion', onion), ('pepper', pepper), ('olive', olive), ('pickle', pickle), ('jalapeno', jalapeno)]
for i, (nm, m) in enumerate(BINS):
    x0 = -18 + i * 3
    # stainless bin walls (rims are walkable)
    K.slab((x0, 8.2, -14.6), (x0 + 0.3, COUNTER_TOP + 0.15, -8.4), steel, bevel=0.04)
    K.slab((x0, 8.2, -14.6), (x0 + 3, COUNTER_TOP + 0.15, -14.3), steel, bevel=0.04)
    K.slab((x0, 8.2, -8.7), (x0 + 3, COUNTER_TOP + 0.15, -8.4), steel, bevel=0.04)
    K.slab((x0, 7.9, -14.6), (x0 + 3, 8.2, -8.4), steel_dark, bevel=0.02, col=None)
    # the toppings themselves
    cx = x0 + 1.65
    if nm == 'lettuce':
        for k in range(14):
            K.sphere(0.8, (cx + ((k * 37) % 9 - 4) * 0.25, 8.4 + (k % 3) * 0.15, -13.6 + k * 0.38), lettuce, seg=12, scale=(1.2, 0.35, 1.0), col=None)
    elif nm == 'tomato':
        for k in range(6):
            K.cyl(1.05, 0.3, (cx, 8.2 + (k % 2) * 0.2, -13.4 + k * 0.85), tomato, seg=24, col=None)
            K.cyl(0.85, 0.32, (cx, 8.22 + (k % 2) * 0.2, -13.4 + k * 0.85), tomato_in, seg=24, col=None)
    elif nm == 'cucumber':
        for k in range(7):
            K.cyl(0.9, 0.25, (cx + (k % 2) * 0.3, 8.2, -13.6 + k * 0.75), cucumber, seg=20, col=None)
            K.cyl(0.75, 0.27, (cx + (k % 2) * 0.3, 8.21, -13.6 + k * 0.75), cucumber_in, seg=20, col=None)
    elif nm == 'onion':
        for k in range(8):
            K.torus(0.7 + (k % 3) * 0.2, 0.09, (cx + (k % 2) * 0.4 - 0.2, 8.3, -13.6 + k * 0.65), onion, axis='y', seg=20, seg2=6)
    elif nm == 'pepper':
        for k in range(9):
            K.torus(0.55, 0.12, (cx + ((k * 5) % 3 - 1) * 0.4, 8.3, -13.8 + k * 0.6), pepper, axis='y', seg=16, seg2=6)
    elif nm == 'olive':
        for k in range(12):
            K.torus(0.35, 0.17, (cx + ((k * 7) % 5 - 2) * 0.45, 8.35, -13.9 + k * 0.45), olive, axis='y', seg=14, seg2=8)
    elif nm == 'pickle':
        for k in range(8):
            K.cyl(0.8, 0.2, (cx + ((k * 3) % 3 - 1) * 0.4, 8.2 + (k % 2) * 0.1, -13.7 + k * 0.66), pickle, seg=18, col=None)
    elif nm == 'jalapeno':
        for k in range(9):
            K.torus(0.5, 0.14, (cx + ((k * 5) % 3 - 1) * 0.4, 8.3, -13.8 + k * 0.6), jalapeno, axis='y', seg=14, seg2=6)
    K.col_box((x0 + 0.3, 7.9, -14.3), (x0 + 3, 8.2, -8.7))
    K.text(nm.upper(), (cx, COUNTER_TOP + 0.4, -14.62), 0.4, black_plastic, depth=0.04)
K.slab((6, 8.2, -14.6), (6.3, COUNTER_TOP + 0.15, -8.4), steel, bevel=0.04)
K.marker('jalapeno_pit', (-18 + 7 * 3 + 1.5, 8.2, -11.5))
# heat shimmer over the jalapeños: a few little flames
fl = K.mat('flame', 0xff7a20, emit=0xff5a10, emit_strength=3, rough=0.5)
for k in range(5):
    K.cyl(0.25, 0.8, (-18 + 21 + 0.6 + (k % 3) * 0.8, 8.4, -13.5 + k * 1.1), fl, r2=0.02, seg=8, col=None, shadow=False)
# sneeze guard: glass wall on the customer side and a walkable top shelf (x -18..26)
K.slab((-18, COUNTER_TOP, -7.4), (26, 13.5, -7.0), glass, bevel=0.02, col=None, shadow=False)
K.col_box((-18, COUNTER_TOP, -7.4), (26, 13.5, -7.0), cam=0)
K.slab((-18, 13.5, -10.0), (26, 13.8, -7.0), glass, bevel=0.03, col=None, shadow=False)
K.col_box((-18, 13.5, -10.0), (26, 13.8, -7.0), cam=0)
for x in range(-18, 27, 8):
    K.cyl(0.2, 4.3, (x, COUNTER_TOP, -7.2), steel, seg=12, col=None)
K.tube([(-18, 13.85, -10.0), (26, 13.85, -10.0)], 0.12, steel)
K.marker('guard_top', (20, 13.8, -8.5))
# the order ticket hanging from the printer
K.slab((7, 13.8, -9.6), (9.2, 15.0, -8.0), black_plastic, bevel=0.1, col=None)
K.plane((1.8, 3.2), (8.1, 12.2, -9.65), paper, pitch=90)
for k, line in enumerate(['ORDER #42', 'FOOTLONG', '1 CHEESE', '2 LETTUCE', '3 TOMATO', '4 OLIVES']):
    K.text(line, (8.1, 13.4 - k * 0.42, -9.6), 0.22, black_plastic, depth=0.01)

# sandwich assembly (x 8..24): wrap paper + the open footlong
K.slab((8, COUNTER_TOP, -14.5), (24.5, 9.55, -8.2), K.mat('wrap', 0xefe9db, tex='paper', tile=2, rough=0.85), bevel=0.0, col=None)
K.extrude([(9, -13.3), (23, -13.3), (23.6, -12.3), (23.6, -10.2), (23, -9.2), (9, -9.2), (8.4, -10.2), (8.4, -12.3)], COUNTER_TOP, 1.2, crust, bevel=0.35)
K.slab((9.2, COUNTER_TOP + 1.1, -12.9), (22.8, COUNTER_TOP + 1.25, -9.6), crumb, bevel=0.1, col=None)
for i, (kind, x) in enumerate((('cheese', 11), ('lettuce', 14.3), ('tomato', 17.6), ('olive', 20.9))):
    K.marker(f'sock_{kind}', (x, COUNTER_TOP + 1.25, -11.25))
    K.text(str(i + 1), (x, COUNTER_TOP + 1.28, -9.95), 0.5, K.mat('sauce_writing', 0xe8d070, rough=0.5), depth=0.03, upright=False)
# the top half of the bread (dyn: drops on when the sandwich is complete)
K.extrude([(9, -13.3), (23, -13.3), (23.6, -12.3), (23.6, -10.2), (23, -9.2), (9, -9.2), (8.4, -10.2), (8.4, -12.3)], 0, 1.6, crust, bevel=0.5, col=None, dyn='DYN_bread_top')
# sauce bottles row behind the bread (decor + pillars)
for i, (c, cap) in enumerate([(0xf6f2e4, 0xe0e0e0), (0xd22a20, 0xd22a20), (0xf2c400, 0xf2c400), (0xe2781a, 0xe2781a), (0xf6f2e4, 0x2a8a3a)]):
    x = 10 + i * 3
    K.lathe([(0, 0), (1.0, 0), (1.1, 0.3), (1.1, 3.6), (0.7, 4.3), (0.3, 4.7), (0.12, 5.6), (0, 5.7)], (x, COUNTER_TOP, -14.2), K.mat(f'bottle{i}', c, rough=0.2, clearcoat=0.6), seg=24, col='cyl')
    K.lathe([(0, 0), (0.75, 0), (0.75, 0.7), (0, 0.7)], (x, COUNTER_TOP + 4.0, -14.2), K.mat(f'cap{i}', cap, rough=0.3), seg=20, col=None)

# AREA 6: the register (x 26..34) — keypad, display, drawer (dyn)
reg = K.mat('register', 0x2a2b30, tex='plastic', tile=2, rough=0.35)
K.slab((26, COUNTER_TOP, -14.5), (33.5, 12.5, -8.5), reg, bevel=0.45)
# receipt printer with a curl of paper, card terminal on a stand
K.slab((32.6, 12.5, -10.6), (34.6, 14.0, -8.6), black_plastic, bevel=0.35)
K.tube([(33.6, 14.0, -9.0), (33.6, 14.6, -8.6), (33.6, 14.4, -8.0), (33.6, 13.0, -7.9), (33.6, 11.6, -8.2)], 0.05, paper)
K.plane((0.9, 2.6), (33.6, 12.8, -7.85), paper, pitch=80)
K.cyl(0.35, 1.2, (24.5, COUNTER_TOP, -13.8), steel_dark, seg=16)
K.slab((23.6, 10.7, -14.6), (25.4, 13.4, -13.0), black_plastic, bevel=0.25)
K.slab((23.8, 12.0, -13.02), (25.2, 13.1, -12.95), K.mat('terminal_screen', 0x102030, emit=0x3a8aff, emit_strength=0.8, rough=0.2), bevel=0.02, col=None)
for r in range(3):
    for c in range(3):
        K.box((0.32, 0.1, 0.25), (24.05 + c * 0.45, 10.95 + r * 0.32, -12.98), white_plastic, bevel=0.03, col=None)
K.slab((27, 12.5, -14), (32.5, 14.5, -9.5), black_plastic, bevel=0.3)
K.slab((27.5, 14.5, -13.5), (32, 17.5, -13.0), black_plastic, bevel=0.15, col=None)
K.slab((27.8, 14.8, -13.02), (31.7, 17.2, -12.9), K.mat('register_screen', 0x0a2a14, emit=0x30ff80, emit_strength=0.6, rough=0.2), bevel=0.02, col=None)
K.text('TOTAL', (29.75, 16.6, -12.88), 0.45, K.mat('lcd', 0x60ff9a, emit=0x60ff9a, emit_strength=2), depth=0.02)
K.text('--.--', (29.75, 15.6, -12.88), 0.6, K.mat('lcd', 0x60ff9a), depth=0.02)
keylabels = ['7', '8', '9', '4', '5', '6', '1', '2', '3', 'C', '0', 'OK']
for r in range(4):
    for c in range(3):
        kx, kz = 27.6 + c * 1.1, -9.6 - r * 1.05
        K.box((0.95, 0.35, 0.85), (kx, 12.67, kz), white_plastic if r < 3 else (red_plastic if c == 0 else green_plastic), bevel=0.12, col=None)
        K.text(keylabels[r * 3 + c], (kx, 12.87, kz), 0.42, black_plastic, depth=0.03, upright=False)
K.marker('keypad', (25.3, COUNTER_TOP, -11.2))
K.slab((26.4, 10.2, -15.05), (33.1, 12.0, -14.4), K.mat('drawer', 0x3a3b42, tex='metal', tile=2, rough=0.3, metal=0.6), bevel=0.12, dyn='DYN_drawer')
K.marker('drawer_spot', (29.7, COUNTER_TOP, -16.5))
# the hidden manager's note (only visible with Notice)
K.slab((25.95, 10.6, -13.2), (26.0, 12.2, -10.6), K.mat('note', 0xfff59a, tex='paper', tile=1, rough=0.8), bevel=0, col=None, dyn='DYN_note')
K.text('DRAWER CODE =', (25.9, 11.9, -11.9), 0.22, black_plastic, yaw=-math.pi / 2, depth=0.01, dyn='DYN_note_t1')
K.text('FOOTLONG x 2', (25.9, 11.45, -11.9), 0.22, black_plastic, yaw=-math.pi / 2, depth=0.01, dyn='DYN_note_t2')
K.text('(no dot)', (25.9, 11.0, -11.9), 0.2, black_plastic, yaw=-math.pi / 2, depth=0.01, dyn='DYN_note_t3')
# cookie display case (breakable glass) with a photo inside

# crumbs, a crumpled napkin and a receipt on the counter top
for k in range(30):
    x = -40 + (k * 37) % 74
    z = -14.2 + (k * 13) % 6
    if -18 < x < 6.5 or 7.5 < x < 24.6:
        continue
    K.sphere(0.12 + (k % 3) * 0.05, (x, COUNTER_TOP + 0.05, z), crust, seg=8, scale=(1.3, 0.6, 1), col=None)
K.sphere(0.9, (-20.5, COUNTER_TOP + 0.5, -14.0), napkin, seg=10, scale=(1.2, 0.6, 1.0), col=None)
K.plane((1.2, 2.6), (33.0, COUNTER_TOP + 0.02, -8.0), paper, yaw=0.4)

# ---------------------------------------------------------------- staff area: lava floor, back counter, oven, cup stairs
K.slab((-54.6, 0.0, -44.6), (54.6, 0.05, -15.0), K.mat('staff_floor', 0x7a2a1a, tex='tiles', tile=4, rough=0.6), bevel=0, col=None)
K.col_box((-55, -1, -45), (55, 0.6, -15.1), kill=1, cam=0)
K.slab((-54.6, 0, -42.5), (48, 8.9, -30), K.mat('back_cab', 0x8a8f96, tex='metal', tile=4, rough=0.4, metal=0.6), bevel=0.2, col=None)
K.slab((-54.6, 8.9, -42.6), (48.3, COUNTER_TOP, -29.7), steel, bevel=0.1, col=None)
K.col_box((-54.6, 0, -42.6), (16, COUNTER_TOP, -29.7))
K.col_box((34, 0, -42.6), (48.3, COUNTER_TOP, -29.7))
K.col_box((16, 0, -42.6), (34, 10.2, -29.7))
# bread proofer + racks on the left of the back counter (set dressing with walkable shelves)
K.slab((-52, COUNTER_TOP, -42), (-40, 28, -32), steel, bevel=0.3)
K.slab((-51.6, 11, -31.98), (-40.4, 27, -31.7), K.mat('proofer_window', 0xffd28a, emit=0xffb050, emit_strength=0.8, rough=0.2, alpha=0.7), bevel=0.05, col=None)
for y in range(12, 27, 4):
    for k in range(3):
        K.cyl(0.6, 3.4, (-49 + k * 3.8, y, -32.2), crust, axis='x', seg=16, col=None)
# baguette rack (open shelves)
for y in (14, 19, 24):
    K.slab((-38, y, -42), (-26, y + 0.3, -36), steel, bevel=0.05)
    for k in range(4):
        K.cyl(0.55, 10.5, (-32, y + 0.85, -41 + k * 1.3), crust, axis='x', seg=16, col=None)
for x in (-38, -26):
    for z in (-42, -36):
        K.cyl(0.2, 25 - COUNTER_TOP, (x, COUNTER_TOP, z), steel, seg=10, col=None)

# the order tray that shuttles between the counters (dyn moving platform)
K.slab((11.2, 9.0, -18.0), (16.8, 9.45, -14.0), K.mat('tray', 0xc8282c, tex='plastic', tile=2, rough=0.35), bevel=0.15, dyn='DYN_tray')
K.marker('tray_front', (14, 9.225, -16.5))
K.marker('tray_back', (14, 9.225, -28.6))

# the conveyor oven (x 16..34, z -40..-30): open conveyor tunnel at y 10.2..15
ov = K.mat('oven_body', 0x2d2f35, tex='metal', tile=3, rough=0.35, metal=0.7)
K.slab((16, 15.0, -40), (34, 18.5, -30), ov, bevel=0.3)                     # roof
K.slab((16, 10.2, -40), (34, 15.0, -39), ov, bevel=0.15)                     # back wall
K.slab((16, 10.2, -30.6), (34, 15.0, -30), glass, bevel=0.05, col=None, shadow=False)  # front window
K.col_box((16, 10.2, -30.6), (34, 15.0, -29.9), cam=0)
K.slab((16, 13.2, -30.9), (34, 15.0, -30.5), ov, bevel=0.1, col=None)
K.text('TOASTY', (25, 17.2, -29.85), 1.0, K.mat('neon_orange', 0xffa040, emit=0xff8a20, emit_strength=2.5), depth=0.08)
# conveyor belt (collider with conv)
belt = K.mat('belt', 0x5d5f66, tex='diamond_plate', tile=1.0, rough=0.4, metal=0.8)
K.slab((14.5, 9.6, -39), (36.5, 10.2, -31), belt, bevel=0.05, col=None)
K.col_box((14.5, 9.6, -39), (36.5, 10.2, -31), conv=[2.5, 0.0])
for x in range(15, 37, 2):
    K.cyl(0.3, 8.2, (x, 9.8, -35), steel, axis='z', seg=10, col=None)
# heat coils across the belt (dyn: the chapter makes them pulse)
for i, x in enumerate((19.5, 23.0, 26.5, 30.0)):
    K.slab((x - 0.35, 10.2, -39), (x + 0.35, 10.8, -31), heat, bevel=0.1, col=None, dyn=f'DYN_coil{i}')
    K.slab((x - 0.35, 14.2, -39), (x + 0.35, 14.9, -31), heat, bevel=0.1, col=None, dyn=f'DYN_coilT{i}')
# cup-sleeve stairs up to the zipline (x 38..47)
cups = K.mat('cup_stack', 0xf3f3f0, tex='paper', tile=2, rough=0.6)
for k in range(6):
    h = 1.8 * (k + 1)
    K.lathe([(0, 0), (1.6, 0), (1.9, h), (0, h)], (38.5 + k * 1.6, COUNTER_TOP, -40 + (k % 2) * 1.5), cups, seg=24)
K.marker('zip2_start', (47.0, COUNTER_TOP + 10.8 + 0.0, -38.5))
K.slab((45.5, COUNTER_TOP, -41.5), (48.2, COUNTER_TOP + 10.8, -36), K.mat('box_cups', 0xd8cfbb, tex='cardboard', tile=3, rough=0.8), bevel=0.2)
# a chip-bag crate with photo 2 behind (breakable)
K.box((3.0, 3.4, 2.2), (42, COUNTER_TOP + 1.7, -32), K.mat('chips', 0xe0402a, tex='plastic', tile=2, rough=0.3, clearcoat=0.6), bevel=0.4, dyn='DYN_chips')
K.marker('photo2', (42, COUNTER_TOP + 0.8, -32))

# ---------------------------------------------------------------- menu boards on the back wall
for i, (x0, title, rows) in enumerate([
    (-40, 'SUBS', [('ITALIAN', '7.49'), ('VEGGIE', '6.99'), ('TUNA', '7.29')]),
    (-12, 'FOOTLONG', [('ANY SUB', '7.49'), ('6-INCH', '4.99'), ('+ CHEESE', '0.50')]),
    (16, 'SIDES', [('COOKIE', '0.99'), ('CHIPS', '1.49'), ('DRINK', '1.99')]),
]):
    K.slab((x0, 19, -44.4), (x0 + 24, 29, -43.8), board_green, bevel=0.15, col=None)
    K.slab((x0 - 0.3, 18.7, -44.5), (x0 + 24.3, 29.3, -44.2), black_plastic, bevel=0.1, col=None)
    K.text(title, (x0 + 12, 27.4, -43.7), 1.6, K.mat('board_title', YELLOW, emit=YELLOW, emit_strength=1.2), depth=0.08)
    for r, (name, price) in enumerate(rows):
        K.text(name, (x0 + 1.5, 24.6 - r * 2.2, -43.7), 1.0, sign_glow, depth=0.05, align='LEFT')
        K.text(price, (x0 + 22.5, 24.6 - r * 2.2, -43.7), 1.0, sign_glow, depth=0.05, align='RIGHT')

# ---------------------------------------------------------------- enemy templates (out of sight)
eye_w = K.mat('eye_white', 0xffffff, rough=0.2)
eye_b = K.mat('eye_black', 0x111111, rough=0.1)
angry = K.mat('brow', 0x1a2a10, rough=0.6)


def eyes(base, sep, r, angry_brows=True, forward=0.0):
    parts = []
    for s in (-1, 1):
        parts.append(K.sphere(r, (base[0] + s * sep, base[1], base[2] + forward), eye_w, seg=14, col=None))
        parts.append(K.sphere(r * 0.5, (base[0] + s * sep, base[1], base[2] + forward + r * 0.75), eye_b, seg=10, col=None))
        if angry_brows:
            b = K.box((r * 2.2, r * 0.35, r * 0.4), (base[0] + s * sep, base[1] + r * 1.1, base[2] + forward + r * 0.6), angry, bevel=0.02, yaw=0, col=None)
            b.rotation_euler = (0, s * 0.45, 0)
            parts.append(b)
    return parts


# angry pickle: bumpy green capsule standing up, with eyes, brows and stubby feet
pk = [K.sphere(0.55, (0, -199.0 + 0.95, 0), pickle, seg=20, scale=(1, 1.65, 1), col=None)]
for k in range(16):
    a = k * 2.4
    pk.append(K.sphere(0.09, (math.cos(a) * 0.52, -199.0 + 0.35 + (k % 8) * 0.17, math.sin(a) * 0.52), K.mat('pickle_bump', 0x7aa63a, rough=0.5), seg=8, col=None))
pk += eyes((0, -199.0 + 1.35, 0.42), 0.2, 0.13)
pk.append(K.box((0.3, 0.06, 0.05), (0, -199.0 + 1.05, 0.55), eye_b, bevel=0.01, col=None))
for s in (-1, 1):
    pk.append(K.sphere(0.16, (s * 0.25, -199.0 + 0.08, 0.1), K.mat('pickle_foot', 0x3e6420, rough=0.6), seg=10, scale=(1, 0.6, 1.4), col=None))
p_obj = K.join(pk, dyn='EN_pickle')
K.origin_bottom(p_obj)

# olive bomb: a shiny black olive with a red pimento "mouth" and a lit fuse
ol = [K.sphere(0.6, (0, -195 + 0.6, 0), olive, seg=22, scale=(1, 0.9, 1.15), col=None)]
ol.append(K.cyl(0.25, 0.12, (0, -195 + 0.6, 0.66), pimento, axis='z', seg=16, col=None))
ol += eyes((0, -195 + 0.9, 0.5), 0.22, 0.12)
ol.append(K.tube([(0, -195 + 1.1, 0), (0.1, -195 + 1.45, -0.05), (0.25, -195 + 1.6, 0)], 0.04, K.mat('fuse', 0x8a6a3a, rough=0.8)))
ol.append(K.sphere(0.1, (0.25, -195 + 1.65, 0), fl, seg=8, col=None))
o_obj = K.join(ol, dyn='EN_olive')
K.origin_bottom(o_obj)

# ---------------------------------------------------------------- spawns, checkpoints, story markers
K.marker('spawn_nico', (31, 0, 36), yaw=math.pi)
K.marker('spawn_eileen', (34, 0, 36), yaw=math.pi)
K.marker('cp_table', (TX, 7.4, TZ + 2))
K.marker('cp_soda', (-36, COUNTER_TOP, 6))
K.marker('cp_bread', (-39, 9.9, -9))
K.marker('cp_bins', (-19.5, COUNTER_TOP, -11))
K.marker('cp_tray', (12, COUNTER_TOP, -10))
K.marker('cp_oven', (8, COUNTER_TOP, -35))
K.marker('cp_register', (35, COUNTER_TOP, -11))
K.marker('photo1', (-46, 20.5, -1))
K.marker('photo3', (24, 14.6, -8.5))
K.marker('reel', (29.7, COUNTER_TOP + 1.0, -17.5))

K.finish('subway', ao_distance=4.0, ao_edge=3.0)

if '--preview' in sys.argv:
    K.render('subway', [
        ((38, 6, 40), (0, 8, 0)),
        ((-20, 22, 10), (-30, 10, -10)),
        ((-6, 16, -2), (4, 9, -12)),
        ((26, 18, -18), (22, 10, -35)),
        ((0, 4, 30), (-10, 6, 20)),
    ], res=(960, 540), samples=28, sun=(55, 20), world=1.2)

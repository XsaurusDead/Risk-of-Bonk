"""Farben und wiederkehrende Bauteile für Sonnengrab (unterirdische Wüste, Pyramiden, Grabkammern)."""
import numpy as np
from geo import *
from asset import Asset, flame, sparks, pulse, spin, swing, bob, steam, drip, fountain, shimmer, wind, flag, Motion

P = dict(
    sand='#e3c48e', sand2='#cfa86c', sand3='#b98d55', duene='#edd3a0',
    kalk='#efe2c4', kalk2='#dccaa3', stein='#d6b37c', stein2='#c39a62', stein3='#a77d4b', fuge='#8f6a40',
    fels='#7a6450', fels2='#5e4c3e', fels3='#94806a', hoehle='#4a3c33',
    gold='#f2c443', gold2='#c99324', gold3='#ffe38a', lapis='#2a4fb0', lapis2='#1c3780', tuerkis='#2fbfae', tuerkis2='#7ae8d8',
    rot='#b5482e', rot2='#8a2f22', schwarz='#2b2420', basalt='#3a322c', weiss='#f6efe0', leinen='#e8dcc0', leinen2='#c9b993',
    holz='#8a5a32', holz2='#6a4426', palme='#3f8a4a', palme2='#5fae5a', palme3='#2d6a3a', stamm='#8a6a44',
    wasser='#3ab0c0', glut='#ffb347', flamme='#ffd27a', flamme2='#ff8a2a', magie='#58f0d8', magieh='#c8fff4', sonne='#ffd75a')


def glyph(seed, s=0.3, th=0.03, col=None, mat='solid'):
    """Hieroglyphen-artiges Zeichen aus Strichen und Kreisen (flach, Vorderseite +Z)."""
    seed = abs(int(seed)); c = col or P['lapis']; out = M()
    kind = seed % 5
    if kind == 0:   # Auge
        out = out + torus(s * 0.32, th * 0.6, 10, 3, c, mat).r(90, 0, 0).s(1.4, 0.7, 1) + disc(s * 0.12, 6, c, mat).r(90, 0, 0)
        out = out + box(th, s * 0.4, th, c, mat).t(0, -s * 0.55, 0)
    elif kind == 1: # Ankh
        out = out + torus(s * 0.18, th * 0.6, 10, 3, c, mat).r(90, 0, 0).s(0.8, 1.1, 1).t(0, s * 0.3, 0)
        out = out + box(th * 1.4, s * 0.6, th, c, mat).t(0, -s * 0.5, 0) + box(s * 0.5, th * 1.4, th, c, mat).t(0, 0.05 * s, 0)
    elif kind == 2: # Vogel
        out = out + ico(s * 0.16, 0, c, mat).s(1.4, 1, 0.3) + cone(s * 0.06, s * 0.2, 3, c, mat).r(0, 0, -90).t(s * 0.2, s * 0.05, 0)
        out = out + box(th, s * 0.3, th, c, mat).t(-s * 0.05, -s * 0.35, 0) + extrude([(-s * 0.2, 0), (-s * 0.45, -s * 0.1), (-s * 0.2, -s * 0.1)], th, c, mat)
    elif kind == 3: # Wellen
        for k in range(3): out = out + box(s * 0.6, th, th, c, mat).t(0, (k - 1) * s * 0.18, 0).r(0, 0, 8 * (k % 2 * 2 - 1))
    else:           # Skarabäus
        out = out + ico(s * 0.18, 0, c, mat).s(1, 1.2, 0.3) + torus(s * 0.12, th * 0.5, 8, 3, c, mat).r(90, 0, 0).t(0, s * 0.3, 0)
        for sx in (-1, 1): out = out + box(s * 0.3, th, th, c, mat).r(0, 0, sx * 30).t(sx * s * 0.25, s * 0.05, 0)
    return out


def glyph_band(L, h, n, seed=1, col=None, mat='solid', depth=0.0):
    out = M()
    for i in range(n):
        x = -L / 2 + (i + 0.5) * L / n
        out = out + glyph(seed + i, h, h * 0.08, col, mat).t(x, 0, depth)
    return out


def lotus_column(h=4.0, r=0.4, col=None, cap=None, band=True, seed=1):
    c = col or P['kalk']
    sh = lathe([(r * 1.05, 0), (r, 0.25), (r * 0.92, h * 0.85), (r * 0.85, h * 0.9)], 10, c).vary(0.04, seed)
    for k in range(10): sh = sh + box(0.05, h * 0.7, 0.04, P['kalk2']).t(0, 0.35, r * 0.93).r(0, k * 36, 0)
    base = lathe([(r * 1.4, 0), (r * 1.4, 0.18), (r * 1.15, 0.25)], 10, P['stein2'])
    capm = lathe([(r * 0.85, h * 0.9), (r * 1.35, h * 0.98), (r * 1.6, h * 1.05), (r * 1.45, h * 1.1)], 10, cap or P['tuerkis'])
    capm = capm + box(r * 2.6, h * 0.05, r * 2.6, P['stein2']).t(0, h * 1.1, 0)
    out = sh + base + capm
    if band:
        out = out + lathe([(r * 0.94, h * 0.62), (r * 0.94, h * 0.7)], 10, P['rot'], cap0=False, cap1=False).s(1.02) + lathe([(r * 0.94, h * 0.72), (r * 0.94, h * 0.76)], 10, P['lapis'], cap0=False, cap1=False).s(1.02)
    return out


def step_pyramid(base=10, h=8, steps=6, col=None, seed=3):
    out = M(); c = col or P['stein']
    for i in range(steps):
        s = base * (1 - i / steps * 0.85); hh = h / steps
        out = out + box(s, hh, s, c if i % 2 else P['stein2']).t(0, i * hh, 0).vary(0.05, seed + i)
    return out


def smooth_pyramid(base=10, h=8, col=None, capcol=None, cap=0.12):
    """Glatte Pyramide mit Goldspitze (Pyramidion)."""
    c = col or P['stein']
    body = lathe([(base * 0.7071, 0), (base * 0.7071 * cap, h * (1 - cap))], 4, c, phase=0.5).vary(0.03, 2)
    tip = lathe([(base * 0.7071 * cap, h * (1 - cap)), (0, h)], 4, capcol or P['gold'], 'gold', phase=0.5)
    return body, tip


def torch_flame(x, y, z, s=1.0):
    fl = lathe([(0.09 * s, 0), (0.075 * s, 0.12 * s), (0, 0.34 * s)], 5, P['flamme2'], 'warm').t(x, y, z)
    core = lathe([(0.05 * s, 0), (0.04 * s, 0.08 * s), (0, 0.2 * s)], 5, P['flamme'], 'warm').t(x, y, z)
    return fl + core


def sand_heap(r=1.0, h=0.5, seed=1, col=None):
    m = blob(r, 1, h / r, 0.1, seed, col or P['sand'], 'sand')
    m.V[:, 1] = np.maximum(m.V[:, 1], 0)
    m.grad(P['sand2'], col or P['duene'], lo=0, hi=h)
    return m


def sand_dust(a, x, y, z, n=3, rise=1.2, cyc=4, size=0.12, seed=1):
    """Aufsteigender Sandstaub als Teile (Kind 'dampf')."""
    rng = np.random.default_rng(seed)
    for i in range(n):
        dx, dz = rng.uniform(-0.3, 0.3, 2)
        a.part(ico(size, 0, P['duene'], 'sand').t(x + dx, y, z + dz), (x + dx, y, z + dz), steam(rise, cyc, 1.6, ph=i / n))

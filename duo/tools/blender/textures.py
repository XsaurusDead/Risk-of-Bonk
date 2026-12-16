"""Procedural, tileable textures for the maps (numpy + Pillow, no downloads).

Every texture is a *detail* texture: mostly light/neutral so a material's colour tints it
(glTF multiplies baseColorFactor with the texture). Each one comes with a normal map.
Files go to duo/assets/tex/<name>.jpg and <name>_n.jpg and are only rebuilt when missing.

    from textures import ensure
    path_albedo, path_normal = ensure('wood_planks')
"""
import os
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, '..', '..', 'assets', 'tex'))
N = 512
rng = np.random.default_rng(7)


# ---------------------------------------------------------------- noise helpers (all tileable)
def value_noise(n, cells, seed=0):
    """Smooth periodic value noise in [0,1]."""
    r = np.random.default_rng(seed)
    g = r.random((cells, cells))
    x = np.linspace(0, cells, n, endpoint=False)
    xi = np.floor(x).astype(int)
    xf = x - xi
    xf = xf * xf * (3 - 2 * xf)
    x0, x1 = xi % cells, (xi + 1) % cells
    a = g[np.ix_(x0, x0)]
    b = g[np.ix_(x0, x1)]
    c = g[np.ix_(x1, x0)]
    d = g[np.ix_(x1, x1)]
    fy = xf[:, None]
    fx = xf[None, :]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def fbm(n, base=4, octaves=5, seed=0, gain=0.5):
    out = np.zeros((n, n))
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        cells = base * (2 ** o)
        if cells > n:
            break
        out += value_noise(n, cells, seed + o * 13) * amp
        tot += amp
        amp *= gain
    return out / tot


def voronoi(n, cells, seed=0):
    """Periodic Voronoi: (F1 distance, F2-F1 edge, cell id)."""
    r = np.random.default_rng(seed)
    jitter = r.random((cells, cells, 2))
    ys, xs = np.mgrid[0:n, 0:n] / n * cells
    f1 = np.full((n, n), 9.0)
    f2 = np.full((n, n), 9.0)
    cid = np.zeros((n, n))
    cy, cx = np.floor(ys).astype(int), np.floor(xs).astype(int)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            gy, gx = cy + dy, cx + dx
            j = jitter[gy % cells, gx % cells]
            py, px = gy + j[..., 0], gx + j[..., 1]
            d = np.hypot(ys - py, xs - px)
            idv = ((gy % cells) * cells + (gx % cells)) / (cells * cells)
            closer = d < f1
            f2 = np.where(closer, f1, np.minimum(f2, d))
            cid = np.where(closer, idv, cid)
            f1 = np.where(closer, d, f1)
    return f1, f2 - f1, cid


def normal_from_height(h, strength=4.0):
    gy, gx = np.gradient(np.pad(h, 1, mode='wrap'))
    gx, gy = gx[1:-1, 1:-1], gy[1:-1, 1:-1]
    nx, ny = -gx * strength * h.shape[0] / 64, gy * strength * h.shape[0] / 64
    nz = np.ones_like(h)
    l = np.sqrt(nx * nx + ny * ny + nz * nz)
    return np.stack([(nx / l) * 0.5 + 0.5, (ny / l) * 0.5 + 0.5, (nz / l) * 0.5 + 0.5], -1)


def tint(gray, rgb):
    return np.clip(gray[..., None] * np.array(rgb)[None, None, :], 0, 1)


# ---------------------------------------------------------------- the textures
def t_wood_planks():
    h = np.zeros((N, N))
    rows = 6
    alb = np.zeros((N, N, 3))
    ys, xs = np.mgrid[0:N, 0:N] / N
    grain = fbm(N, 2, 5, 1)
    for r in range(rows):
        sel = (ys >= r / rows) & (ys < (r + 1) / rows)
        off = rng.random()
        lines = np.sin((xs * 3 + grain * 2.5 + off * 5) * 40 + np.sin(ys * 90 + off * 9) * 0.6) * 0.5 + 0.5
        tone = 0.82 + rng.random() * 0.16
        v = tone * (0.86 + lines * 0.14) * (0.92 + fbm(N, 8, 3, 30 + r) * 0.08)
        alb[sel] = tint(v, (1, 0.97, 0.93))[sel]
        h[sel] = (0.7 + lines * 0.3)[sel]
    # board joints (rows) and staggered butt joints
    gap = (np.abs((ys * rows) % 1) < 0.012) | (np.abs((ys * rows) % 1) > 0.988)
    for r in range(rows):
        xj = (r * 0.37) % 1
        sel = (ys >= r / rows) & (ys < (r + 1) / rows) & (np.abs(xs - xj) < 0.004)
        gap |= sel
    alb[gap] *= 0.45
    h[gap] = 0
    return alb, h, 3.0


def t_wood_grain():
    ys, xs = np.mgrid[0:N, 0:N] / N
    g = fbm(N, 2, 5, 3)
    rings = np.sin((ys + g * 0.7) * 60) * 0.5 + 0.5
    v = 0.8 + rings * 0.14 + fbm(N, 16, 3, 4) * 0.06
    return tint(v, (1, 0.96, 0.9)), rings * 0.5, 1.6


def t_tiles(n=8, grout=0.035, bevel=0.06):
    ys, xs = np.mgrid[0:N, 0:N] / N * n
    fx, fy = xs % 1, ys % 1
    edge = np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy))
    tile_id = (np.floor(xs) * 7 + np.floor(ys) * 13) % 5 / 5
    h = np.clip(edge / bevel, 0, 1)
    h[edge < grout / 2] = 0
    v = 0.9 + tile_id * 0.06 + fbm(N, 16, 3, 5) * 0.05
    v = np.where(edge < grout / 2, 0.55, v)
    return tint(v, (1, 1, 1)), h, 2.5


def t_tiles_large():
    return t_tiles(4, 0.02, 0.04)


def t_checker():
    ys, xs = np.mgrid[0:N, 0:N] / N * 8
    c = ((np.floor(xs) + np.floor(ys)) % 2)
    v = 0.25 + c * 0.7 + fbm(N, 16, 3, 6) * 0.05
    fx, fy = xs % 1, ys % 1
    edge = np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy))
    h = np.clip(edge / 0.03, 0, 1)
    return tint(v, (1, 1, 1)), h, 1.5


def t_brick():
    rows = 8
    ys, xs = np.mgrid[0:N, 0:N] / N
    yr = ys * rows
    row = np.floor(yr)
    xr = xs * 4 + (row % 2) * 0.5
    fx, fy = xr % 1, yr % 1
    mortar = (fy < 0.07) | (fx < 0.035)
    bid = (np.floor(xr) * 17 + row * 31) % 11 / 11
    v = 0.75 + bid * 0.2 + fbm(N, 16, 4, 8) * 0.12
    v = np.where(mortar, 0.92, v)
    alb = tint(v, (1, 1, 1))
    alb[~mortar] *= np.array([1.0, 0.93, 0.9])
    h = np.where(mortar, 0.0, 0.8 + fbm(N, 32, 3, 9) * 0.2)
    return alb, h, 4.0


def t_stone():
    f1, edge, cid = voronoi(N, 7, 11)
    h = np.clip(edge * 4, 0, 1) * (0.8 + fbm(N, 16, 4, 12) * 0.2)
    v = 0.72 + cid * 0.22 + fbm(N, 32, 3, 13) * 0.1
    v = np.where(edge < 0.04, 0.5, v)
    return tint(v, (1, 1, 1)), h, 4.0


def t_cobble():
    f1, edge, cid = voronoi(N, 12, 21)
    h = np.clip(edge * 6, 0, 1) ** 0.6
    v = 0.65 + cid * 0.25 + fbm(N, 32, 3, 22) * 0.1
    v = np.where(edge < 0.05, 0.4, v)
    return tint(v, (1, 1, 1)), h, 5.0


def t_plaster():
    h = fbm(N, 8, 6, 31)
    v = 0.9 + h * 0.1
    return tint(v, (1, 1, 1)), h * 0.6, 1.2


def t_concrete():
    h = fbm(N, 6, 6, 41)
    pits = (value_noise(N, 64, 42) > 0.93).astype(float)
    v = 0.82 + h * 0.14 - pits * 0.15
    return tint(v, (1, 1, 1)), h * 0.5 - pits * 0.3, 1.5


def t_metal():
    ys, xs = np.mgrid[0:N, 0:N] / N
    streak = fbm(N, 64, 2, 51)[:, :1].repeat(N, 1) * 0.5 + fbm(N, 4, 3, 52) * 0.5
    v = 0.86 + streak * 0.12
    return tint(v, (1, 1, 1)), streak * 0.15, 0.6


def t_diamond_plate():
    ys, xs = np.mgrid[0:N, 0:N] / N * 10
    fx, fy = xs % 1, ys % 1
    a = np.abs((fx - 0.25) + (fy - 0.25))
    b = np.abs((fx - 0.75) - (fy - 0.75))
    bump = np.maximum(np.clip(1 - np.hypot(fx - 0.25, fy - 0.25) * 5, 0, 1) * (a < 0.16), np.clip(1 - np.hypot(fx - 0.75, fy - 0.75) * 5, 0, 1) * (b < 0.16))
    v = 0.84 + fbm(N, 8, 3, 53) * 0.12 + bump * 0.06
    return tint(v, (1, 1, 1)), bump, 3.0


def t_fabric():
    ys, xs = np.mgrid[0:N, 0:N] / N * 96
    w = (np.sin(xs * np.pi) ** 2) * ((np.floor(ys) % 2) * 0.5 + 0.5) + (np.sin(ys * np.pi) ** 2) * ((np.floor(xs) % 2) * 0.5 + 0.5)
    v = 0.8 + w * 0.12 + fbm(N, 8, 3, 61) * 0.08
    return tint(v, (1, 1, 1)), w * 0.5, 1.4


def t_carpet():
    h = value_noise(N, 256, 62) * 0.6 + fbm(N, 16, 3, 63) * 0.4
    v = 0.82 + h * 0.18
    return tint(v, (1, 1, 1)), h, 1.0


def t_grass():
    blades = value_noise(N, 128, 71) ** 3
    h = fbm(N, 8, 5, 72) * 0.5 + blades * 0.8
    v = 0.7 + h * 0.3
    alb = tint(v, (1, 1, 1))
    alb[..., 0] *= 0.92 + fbm(N, 4, 3, 73) * 0.1
    return alb, h, 2.5


def t_sand():
    h = fbm(N, 16, 5, 81) * 0.5 + value_noise(N, 256, 82) * 0.5
    ys, xs = np.mgrid[0:N, 0:N] / N
    ripples = np.sin((ys + fbm(N, 2, 3, 83) * 0.3) * 30 * np.pi) * 0.5 + 0.5
    v = 0.86 + h * 0.1 + ripples * 0.04
    return tint(v, (1, 1, 1)), h * 0.4 + ripples * 0.3, 1.5


def t_dirt():
    h = fbm(N, 8, 6, 91)
    stones = (value_noise(N, 48, 92) > 0.82).astype(float) * value_noise(N, 48, 93)
    v = 0.72 + h * 0.2 + stones * 0.1
    return tint(v, (1, 1, 1)), h * 0.6 + stones, 3.0


def t_snow():
    h = fbm(N, 8, 6, 101)
    sparkle = (value_noise(N, 256, 102) > 0.97).astype(float)
    v = 0.94 + h * 0.05 + sparkle * 0.05
    return tint(v, (1, 1, 1)), h * 0.5, 1.0


def t_bread_crust():
    f1, edge, cid = voronoi(N, 10, 111)
    h = fbm(N, 8, 5, 112) * 0.6 + np.clip(edge * 3, 0, 1) * 0.4
    v = 0.78 + h * 0.22 - (edge < 0.04) * 0.12
    return tint(v, (1, 1, 1)), h, 3.0


def t_bread_crumb():
    holes = value_noise(N, 64, 121)
    holes2 = value_noise(N, 128, 122)
    h = 1 - np.clip((holes - 0.62) * 6, 0, 1) - np.clip((holes2 - 0.7) * 5, 0, 1) * 0.6
    v = 0.9 + h * 0.1 - (1 - h) * 0.25
    return tint(v, (1, 1, 1)), h, 3.0


def t_lettuce():
    ys, xs = np.mgrid[0:N, 0:N] / N
    veins = np.abs(np.sin((xs + fbm(N, 4, 3, 131) * 0.4) * 14 * np.pi))
    v = 0.78 + (1 - veins) * 0.12 + fbm(N, 16, 3, 132) * 0.1
    h = fbm(N, 6, 5, 133) * 0.7 + (veins < 0.08) * 0.3
    return tint(v, (1, 1, 1)), h, 3.0


def t_cheese():
    h = fbm(N, 8, 4, 141) * 0.3 + 0.7
    v = 0.92 + fbm(N, 16, 3, 142) * 0.08
    return tint(v, (1, 1, 1)), h, 0.8


def t_paper():
    h = fbm(N, 16, 6, 151)
    v = 0.94 + h * 0.06
    return tint(v, (1, 1, 1)), h * 0.3, 0.8


def t_cardboard():
    ys, xs = np.mgrid[0:N, 0:N] / N
    flutes = np.sin(xs * 160 * np.pi) * 0.5 + 0.5
    fib = fbm(N, 32, 4, 161)
    v = 0.84 + fib * 0.12 + flutes * 0.03
    return tint(v, (1, 1, 1)), flutes * 0.25 + fib * 0.3, 1.2


def t_marble():
    ys, xs = np.mgrid[0:N, 0:N] / N
    t = fbm(N, 3, 6, 171)
    veins = np.abs(np.sin((xs + ys + t * 2.2) * 5 * np.pi)) ** 0.25
    v = 0.78 + veins * 0.22
    return tint(v, (1, 1, 1)), veins * 0.1, 0.4


def t_leather():
    f1, edge, cid = voronoi(N, 40, 181)
    h = np.clip(edge * 8, 0, 1) * 0.7 + fbm(N, 8, 3, 182) * 0.3
    v = 0.82 + h * 0.15
    return tint(v, (1, 1, 1)), h, 2.0


def t_bark():
    ys, xs = np.mgrid[0:N, 0:N] / N
    g = fbm(N, 4, 5, 191)
    ridges = np.abs(np.sin((xs + g * 0.3) * 12 * np.pi)) ** 0.5
    v = 0.62 + ridges * 0.3 + fbm(N, 32, 3, 192) * 0.08
    return tint(v, (1, 1, 1)), ridges, 5.0


def t_leaves():
    f1, edge, cid = voronoi(N, 18, 201)
    h = np.clip(1 - f1 * 1.6, 0, 1)
    v = 0.62 + cid * 0.3 + h * 0.08
    return tint(v, (1, 1, 1)), h, 3.0


def t_roof():
    rows = 10
    ys, xs = np.mgrid[0:N, 0:N] / N
    yr = ys * rows
    row = np.floor(yr)
    xr = xs * 6 + (row % 2) * 0.5
    fx, fy = xr % 1, yr % 1
    shape = 1 - (np.hypot(fx - 0.5, np.maximum(0, fy - 0.45) * 1.2) * 1.6)
    h = np.clip(fy * 0.7 + shape * 0.3, 0, 1)
    v = 0.75 + ((np.floor(xr) * 13 + row * 7) % 5) / 5 * 0.15 + fbm(N, 16, 3, 211) * 0.1
    v = np.where(fx < 0.03, 0.5, v)
    return tint(v, (1, 1, 1)), h, 3.0


def t_damask():
    """Goth wallpaper: an ornament repeat."""
    ys, xs = np.mgrid[0:N, 0:N] / N * 4
    fx, fy = xs % 1 - 0.5, ys % 1 - 0.5
    r = np.hypot(fx, fy * 0.8)
    a = np.arctan2(fy, fx)
    petal = (np.abs(np.sin(a * 4)) * 0.18 + 0.12 > r) & (r > 0.06)
    curl = np.abs(np.sin(r * 40 + a * 2)) < 0.15
    orn = petal | (curl & (r < 0.42) & (r > 0.3))
    stripe = (np.abs(fx) > 0.48)
    v = 0.78 + orn * 0.18 + stripe * 0.06 + fbm(N, 16, 2, 221) * 0.03
    return tint(v, (1, 1, 1)), orn * 0.4, 1.0


def t_rust():
    h = fbm(N, 6, 6, 231)
    spots = np.clip((fbm(N, 4, 5, 232) - 0.5) * 4, 0, 1)
    v = 0.8 + h * 0.15
    alb = tint(v, (1, 1, 1))
    alb = alb * (1 - spots[..., None]) + spots[..., None] * np.array([0.62, 0.36, 0.2]) * (0.8 + h[..., None] * 0.3)
    return alb, h * 0.5 + spots * 0.3, 2.0


def t_water():
    h = fbm(N, 4, 5, 241)
    ys, xs = np.mgrid[0:N, 0:N] / N
    caust = np.abs(np.sin((xs + h * 0.5) * 20) * np.sin((ys + h * 0.5) * 20))
    v = 0.85 + caust * 0.15
    return tint(v, (1, 1, 1)), h * 0.6, 1.5


def t_noise():
    h = fbm(N, 8, 5, 251)
    return tint(0.85 + h * 0.15, (1, 1, 1)), h * 0.3, 0.8


def t_plastic():
    h = value_noise(N, 128, 261) * 0.3
    return tint(0.95 + h * 0.05, (1, 1, 1)), h, 0.3


def t_meat():
    h = fbm(N, 8, 5, 271)
    marb = np.clip((fbm(N, 6, 5, 272) - 0.55) * 5, 0, 1)
    v = 0.8 + h * 0.15 + marb * 0.25
    return tint(v, (1, 1, 1)), h * 0.5, 1.2


def t_seeds():
    f1, edge, cid = voronoi(N, 16, 281)
    seed = np.clip(1 - f1 * 3, 0, 1)
    v = 0.85 + seed * 0.15 - (edge < 0.03) * 0.1
    return tint(v, (1, 1, 1)), seed, 2.0


def t_stars():
    """Night sky / magic: dark with sparkles (use with emissive)."""
    s = (value_noise(N, 256, 291) > 0.985).astype(float) + (value_noise(N, 128, 292) > 0.992).astype(float)
    neb = fbm(N, 3, 5, 293)
    v = np.clip(0.1 + neb * 0.25 + s, 0, 1)
    return tint(v, (1, 1, 1)), s * 0.1, 0.1


def t_circuit():
    """Printed circuit board traces."""
    r = np.random.default_rng(301)
    img = np.zeros((N, N))
    for _ in range(220):
        x, y = r.integers(0, N, 2)
        horiz = r.random() < 0.5
        length = r.integers(20, 160)
        w = r.integers(2, 5)
        if horiz:
            img[y:y + w, x:x + length] = 1
        else:
            img[y:y + length, x:x + w] = 1
        img[max(0, y - 4):y + 5, max(0, x - 4):x + 5] = 1
    img = np.roll(img, 0)
    v = 0.6 + img * 0.4
    return tint(v, (1, 1, 1)), img * 0.6, 2.0


def t_ice():
    f1, edge, cid = voronoi(N, 6, 311)
    cracks = (edge < 0.02).astype(float)
    v = 0.9 + fbm(N, 8, 4, 312) * 0.1 - cracks * 0.15
    return tint(v, (1, 1, 1)), fbm(N, 8, 4, 313) * 0.3 - cracks * 0.3, 1.5


TEXTURES = {k[2:]: v for k, v in globals().items() if k.startswith('t_') and callable(v)}


def ensure(name):
    """Make sure <name>.jpg and <name>_n.jpg exist; return their paths."""
    os.makedirs(OUT, exist_ok=True)
    a = os.path.join(OUT, name + '.jpg')
    n = os.path.join(OUT, name + '_n.jpg')
    if not (os.path.exists(a) and os.path.exists(n)):
        alb, h, strength = TEXTURES[name]()
        Image.fromarray((np.clip(alb, 0, 1) * 255).astype(np.uint8)).save(a, quality=88)
        Image.fromarray((normal_from_height(h, strength) * 255).astype(np.uint8)).save(n, quality=92)
    return a, n


if __name__ == '__main__':
    import sys
    names = sys.argv[1:] or list(TEXTURES)
    for k in names:
        print(k, ensure(k))


# ================================================================ chapter 'beach' (Salt & Sand)
def _beach_stripes(cols, widths=None, n_rep=1, grain=0.06, seed=0):
    """Vertical stripes along u (image columns): cols = [(r,g,b), …] in 0..1."""
    ys, xs = np.mgrid[0:N, 0:N] / N
    widths = widths or [1] * len(cols)
    tot = sum(widths)
    edges = np.cumsum([0] + widths) / tot
    u = (xs * n_rep) % 1
    alb = np.zeros((N, N, 3))
    for i, c in enumerate(cols):
        sel = (u >= edges[i]) & (u < edges[i + 1])
        alb[sel] = np.array(c)
    weave = fbm(N, 32, 3, 500 + seed)
    alb *= (1 - grain) + weave[..., None] * grain
    h = np.zeros((N, N))
    for e in edges[1:-1]:
        h += np.exp(-((u - e) * 140) ** 2)
    return np.clip(alb, 0, 1), weave * 0.3 + h * 0.4


def t_beach_towel_n():
    """Nico's towel: black terry with red / white punk stripes and a checker band."""
    ys, xs = np.mgrid[0:N, 0:N] / N
    alb = np.full((N, N, 3), 0.07)
    red, white = np.array([0.72, 0.08, 0.12]), np.array([0.92, 0.9, 0.88])
    for a, b, c in [(0.10, 0.14, red), (0.16, 0.18, white), (0.82, 0.84, white), (0.86, 0.90, red)]:
        alb[(xs >= a) & (xs < b)] = c
    chk = ((np.floor(xs * 32) + np.floor(ys * 32)) % 2 == 0) & (xs > 0.44) & (xs < 0.56)
    alb[chk] = white * 0.95
    alb[(xs > 0.44) & (xs < 0.56) & ~chk] = 0.06
    loops = value_noise(N, 256, 510)
    alb *= 0.8 + loops[..., None] * 0.3
    return np.clip(alb, 0, 1), loops * 0.8, 2.5


def t_beach_towel_e():
    """Eileen's towel: aubergine with little crescent moons and stars, lace-white border lines."""
    ys, xs = np.mgrid[0:N, 0:N] / N
    alb = np.zeros((N, N, 3)) + np.array([0.20, 0.08, 0.26])
    g = 6
    fx, fy = (xs * g) % 1, (ys * g + (np.floor(xs * g) % 2) * 0.5) % 1
    d1 = np.hypot(fx - 0.5, fy - 0.5)
    d2 = np.hypot(fx - 0.58, fy - 0.45)
    moon = (d1 < 0.2) & (d2 > 0.17)
    sx, sy = (xs * g + 0.5) % 1, (ys * g) % 1
    ang = np.arctan2(sy - 0.5, sx - 0.5)
    rr = np.hypot(sx - 0.5, sy - 0.5)
    star = rr < 0.035 + 0.035 * np.abs(np.cos(ang * 2.5)) ** 3
    alb[moon] = [0.95, 0.88, 0.62]
    alb[star & ~moon] = [0.9, 0.86, 0.95]
    border = ((xs < 0.03) | (xs > 0.97)) | ((xs > 0.045) & (xs < 0.055)) | ((xs > 0.945) & (xs < 0.955))
    alb[border] = [0.9, 0.88, 0.92]
    loops = value_noise(N, 256, 511)
    alb *= 0.82 + loops[..., None] * 0.28
    return np.clip(alb, 0, 1), loops * 0.8 + moon * 0.3, 2.5


def t_beach_windbreak():
    c = [(0.12, 0.3, 0.62), (0.95, 0.94, 0.9), (0.78, 0.15, 0.16), (0.95, 0.94, 0.9), (0.98, 0.72, 0.16), (0.95, 0.94, 0.9)]
    alb, h = _beach_stripes(c, [3, 1, 3, 1, 3, 1], 1, 0.1, 1)
    return alb, h, 1.5


def t_beach_awning():
    alb, h = _beach_stripes([(0.96, 0.62, 0.72), (0.98, 0.95, 0.9)], [1, 1], 4, 0.08, 2)
    return alb, h, 1.5


def t_beach_waffle():
    ys, xs = np.mgrid[0:N, 0:N] / N
    a = ((xs + ys) * 8) % 1
    b = ((xs - ys) * 8) % 1
    ridge = np.minimum(np.minimum(a, 1 - a), np.minimum(b, 1 - b))
    h = np.clip(ridge * 6, 0, 1)
    v = 0.72 + (1 - h) * 0.25 + fbm(N, 16, 3, 520) * 0.08
    alb = tint(v, (1, 0.93, 0.82))
    return alb, 1 - h, 4.0


def t_beach_shell():
    """Ribbed shell: radial-ish ribs with growth lines."""
    ys, xs = np.mgrid[0:N, 0:N] / N
    ribs = np.abs(np.sin(xs * 24 * np.pi)) ** 0.6
    growth = np.sin(ys * 60 * np.pi + fbm(N, 4, 3, 530) * 6) * 0.5 + 0.5
    v = 0.78 + ribs * 0.14 + growth * 0.06 + fbm(N, 16, 3, 531) * 0.05
    return tint(v, (1, 0.98, 0.95)), ribs * 0.7 + growth * 0.2, 3.0


def t_beach_rock():
    f1, edge, cid = voronoi(N, 9, 540)
    h = fbm(N, 8, 6, 541) * 0.7 + np.clip(edge * 3, 0, 1) * 0.3
    strata = np.sin(np.mgrid[0:N, 0:N][0] / N * 18 * np.pi + fbm(N, 4, 4, 542) * 4) * 0.5 + 0.5
    lich = np.clip((fbm(N, 16, 4, 543) - 0.62) * 5, 0, 1)
    v = 0.62 + h * 0.25 + strata * 0.08
    alb = tint(v, (1, 0.97, 0.92))
    alb = alb * (1 - lich[..., None] * 0.6) + lich[..., None] * np.array([0.78, 0.7, 0.42]) * 0.6
    return np.clip(alb, 0, 1), h + strata * 0.2, 4.0


def t_beach_sand2():
    """Golden-hour beach sand: ripples, grains, a few shell crumbs."""
    ys, xs = np.mgrid[0:N, 0:N] / N
    warp = fbm(N, 3, 4, 550)
    rip = np.sin((ys * 7 + warp * 1.6) * 2 * np.pi) * 0.5 + 0.5
    rip = rip ** 1.6
    grains = value_noise(N, 256, 551)
    crumbs = (value_noise(N, 96, 552) > 0.9).astype(float) * value_noise(N, 96, 553)
    v = 0.8 + rip * 0.1 + grains * 0.07 + crumbs * 0.12 - fbm(N, 6, 4, 554) * 0.06
    alb = tint(v, (1, 0.97, 0.9))
    return alb, rip * 0.7 + grains * 0.3, 2.0


TEXTURES.update({k[2:]: v for k, v in list(globals().items()) if k.startswith('t_beach_') and callable(v)})


# ================================================================ chapter: academy (content textures)
# These are full-colour "content" textures: use them with a white material colour.
from PIL import ImageDraw, ImageFont


def _font(names, size):
    for n in names:
        for d in ('/usr/share/fonts/truetype/freefont/', '/usr/share/fonts/truetype/dejavu/', '/usr/share/fonts/truetype/liberation/'):
            try:
                return ImageFont.truetype(d + n, size)
            except Exception:
                pass
    return ImageFont.load_default()


def _from_img(img, h=None, strength=1.0):
    a = np.asarray(img.convert('RGB')).astype(float) / 255
    if h is None:
        h = a.mean(-1) * 0.3
    return a, h, strength


ACADEMY_RUNES = {
    'N': [[(0.5, 0), (0.5, 1)], [(0.25, 0.68), (0.75, 0.38)]],
    'O': [[(0.5, 1), (0.78, 0.64), (0.5, 0.3), (0.22, 0.64), (0.5, 1)], [(0.36, 0.47), (0.14, 0)], [(0.64, 0.47), (0.86, 0)]],
    'I': [[(0.5, 0), (0.5, 1)], [(0.3, 0.14), (0.7, 0.14)]],
    'R': [[(0.3, 0), (0.3, 1)], [(0.3, 1), (0.72, 0.76), (0.3, 0.52)], [(0.3, 0.52), (0.74, 0)]],
    'A': [[(0.35, 0), (0.35, 1)], [(0.35, 1), (0.72, 0.76)], [(0.35, 0.72), (0.72, 0.48)]],
    'E': [[(0.2, 0), (0.2, 1), (0.5, 0.64), (0.8, 1), (0.8, 0)]],
    'L': [[(0.4, 0), (0.4, 1), (0.76, 0.7)]],
    'M': [[(0.2, 0), (0.2, 1), (0.8, 0.55)], [(0.8, 0), (0.8, 1), (0.2, 0.55)]],
    'S': [[(0.3, 1), (0.7, 0.66), (0.3, 0.34), (0.7, 0)]],
    'T': [[(0.5, 0), (0.5, 1)], [(0.2, 0.7), (0.5, 1), (0.8, 0.7)]],
    'U': [[(0.3, 0), (0.3, 1), (0.72, 0.8), (0.72, 0)]],
    'X': [[(0.2, 0.08), (0.8, 0.92)], [(0.2, 0.92), (0.8, 0.08)]],
}


def t_academy_books():
    """Two shelf rows of book spines per repeat (1 m tile = rows 0.5 m)."""
    W = 512
    r = np.random.default_rng(401)
    img = Image.new('RGB', (W, W), (24, 16, 12))
    d = ImageDraw.Draw(img)
    hm = np.zeros((W, W))
    pal = [(98, 24, 30), (30, 56, 40), (34, 40, 78), (92, 62, 30), (40, 28, 22), (120, 92, 44), (68, 32, 74), (20, 20, 24), (130, 40, 36), (56, 70, 64), (150, 120, 80), (70, 46, 34)]
    for row in range(2):
        y1 = W - row * (W // 2) - 14          # shelf board top (image y grows downward)
        y0 = y1 - (W // 2) + 30
        d.rectangle([0, y1, W, y1 + 14], fill=(70, 44, 28))
        d.line([0, y1, W, y1], fill=(110, 76, 48), width=2)
        x = 0
        while x < W:
            bw = int(r.integers(9, 26))
            bh = int((y1 - y0) * r.uniform(0.7, 0.98))
            c = np.array(pal[int(r.integers(0, len(pal)))]) * r.uniform(0.75, 1.15)
            lean = 0
            top = y1 - bh
            for i in range(bw):
                if x + i >= W:
                    break
                k = math.sin(math.pi * (i + 0.5) / bw)
                cc = tuple(int(min(255, v * (0.55 + 0.6 * k))) for v in c)
                d.line([x + i, top, x + i, y1 - 1], fill=cc)
                hm[top:y1, x + i] = 0.4 + 0.6 * k
            # gilt bands and a label
            g = (196, 160, 80) if r.random() < 0.7 else (200, 200, 190)
            for yy in (top + int(bh * 0.1), y1 - int(bh * 0.12)):
                d.rectangle([x + 1, yy, x + bw - 2, yy + 2], fill=g)
            if r.random() < 0.35:
                d.rectangle([x + 2, top + int(bh * 0.35), x + bw - 3, top + int(bh * 0.5)], fill=(214, 196, 150))
            d.line([x + bw - 1, top, x + bw - 1, y1], fill=(10, 6, 4))
            x += bw + (int(r.integers(0, 3)) if r.random() < 0.2 else 0)
            if r.random() < 0.04:
                x += int(r.integers(10, 26))  # a gap where a book is missing
    a = np.asarray(img).astype(float) / 255
    return a, hm, 2.0


import math  # noqa: E402


def t_academy_glass():
    """Leaded stained glass panes (emissive)."""
    f1, edge, cid = voronoi(N, 9, 411)
    pal = np.array([(0.75, 0.12, 0.16), (0.12, 0.25, 0.75), (0.85, 0.62, 0.12), (0.16, 0.55, 0.3), (0.5, 0.18, 0.62), (0.2, 0.55, 0.8), (0.9, 0.85, 0.6)])
    idx = (cid * 997).astype(int) % len(pal)
    col = pal[idx] * (0.8 + fbm(N, 16, 3, 412)[..., None] * 0.4)
    lead = edge < 0.06
    col[lead] = (0.05, 0.04, 0.04)
    ys, xs = np.mgrid[0:N, 0:N] / N
    frame = (np.abs(((xs * 4) % 1) - 0.5) > 0.485) | (np.abs(((ys * 4) % 1) - 0.5) > 0.485)
    col[frame] = (0.04, 0.03, 0.03)
    return np.clip(col, 0, 1), (~(lead | frame)).astype(float) * 0.5, 2.0


def t_academy_rose():
    """A round rose window (map it 0..1 across a disc)."""
    W = 512
    ys, xs = (np.mgrid[0:W, 0:W] + 0.5) / W * 2 - 1
    r = np.hypot(xs, ys)
    a = np.arctan2(ys, xs)
    pal = np.array([(0.75, 0.1, 0.15), (0.1, 0.22, 0.72), (0.88, 0.66, 0.15), (0.45, 0.15, 0.6), (0.15, 0.5, 0.3)])
    ring = np.floor(r * 5).clip(0, 4).astype(int)
    seg = np.floor((a / (2 * np.pi) + 0.5) * 12 + ring * 0.5).astype(int)
    col = pal[(ring * 3 + seg) % len(pal)]
    petal = np.abs(np.sin(a * 6)) * 0.35 + 0.35
    col = np.where((r < petal)[..., None] & (r > 0.18)[..., None], pal[(seg % 2) * 2 + 1], col)
    col = col * (0.8 + fbm(W, 16, 3, 421)[..., None] * 0.35)
    lead = (np.abs(((r * 5) % 1) - 0.5) > 0.46) | (np.abs(((a / (2 * np.pi) * 12) % 1) - 0.5) > 0.47) | (np.abs(r - petal) < 0.012)
    col[lead] = (0.05, 0.04, 0.04)
    centre = r < 0.16
    col[centre] = np.array((0.95, 0.8, 0.35)) * (0.8 + 0.2 * (1 - r[centre] / 0.16))[..., None]
    col[r > 0.98] = (0.05, 0.04, 0.04)
    return np.clip(col, 0, 1), (~lead).astype(float) * 0.4, 2.0


def t_academy_portrait():
    """A painted portrait of a stern old teacher (oil, dark background). Map 0..1 across the canvas."""
    W = 512
    ys, xs = (np.mgrid[0:W, 0:W] + 0.5) / W
    yy = 1 - ys
    bg = np.array((0.16, 0.13, 0.09)) * (0.6 + 0.8 * np.exp(-((xs - 0.45) ** 2 + (yy - 0.6) ** 2) * 6))[..., None]
    col = bg + fbm(W, 8, 4, 431)[..., None] * 0.05
    # robe / shoulders
    body = ((xs - 0.5) ** 2 / 0.16 + (yy - 0.0) ** 2 / 0.3) < 1
    col[body] = np.array((0.12, 0.1, 0.16)) + fbm(W, 12, 3, 432)[body][..., None] * 0.06
    collar = body & (np.abs(xs - 0.5) < 0.09 + (0.36 - yy) * 0.3) & (yy > 0.2) & (yy < 0.38)
    col[collar] = (0.82, 0.78, 0.68)
    # head
    head = ((xs - 0.5) ** 2 / 0.018 + (yy - 0.52) ** 2 / 0.03) < 1
    shade = np.clip(0.75 + (0.5 - xs) * 1.5, 0.4, 1.1)
    col[head] = (np.array((0.86, 0.66, 0.52)) * shade[head][..., None])
    hair = ((xs - 0.5) ** 2 / 0.028 + (yy - 0.6) ** 2 / 0.03) < 1
    hair &= ~head | (yy > 0.64)
    col[hair] = (0.78, 0.78, 0.8)
    beard = ((xs - 0.5) ** 2 / 0.01 + (yy - 0.4) ** 2 / 0.012) < 1
    col[beard & ~collar] = (0.85, 0.85, 0.86)
    for ex in (0.46, 0.54):
        eye = ((xs - ex) ** 2 + (yy - 0.53) ** 2) < 0.00018
        col[eye] = (0.08, 0.06, 0.05)
    hat = (np.abs(xs - 0.5) < (0.8 - yy) * 0.45) & (yy > 0.64) & (yy < 0.86)
    col[hat] = (0.14, 0.1, 0.2)
    craq = (value_noise(W, 128, 433) > 0.8) * 0.06
    col = col * (1 - craq[..., None])
    return np.clip(col, 0, 1), fbm(W, 32, 3, 434) * 0.3, 1.5


def t_academy_runekey():
    """A stone tablet: the twelve runes and their letters (map 0..1)."""
    W = 1024
    base = (np.array((0.55, 0.52, 0.48)) * (0.8 + fbm(W, 8, 5, 441) * 0.3)[..., None])
    img = Image.fromarray((np.clip(base, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    ft = _font(['FreeSerifBold.ttf', 'DejaVuSerif-Bold.ttf'], 74)
    fh = _font(['FreeSerifBold.ttf', 'DejaVuSerif-Bold.ttf'], 60)
    d.text((W // 2, 70), 'THE OLD LETTERS', fill=(40, 34, 30), font=fh, anchor='mm')
    keys = ['A', 'E', 'S', 'M', 'R', 'T', 'N', 'X', 'L', 'O', 'U', 'I']
    for i, k in enumerate(keys):
        cx = 150 + (i % 4) * 240
        cy = 250 + (i // 4) * 290
        for stroke in ACADEMY_RUNES[k]:
            pts = [(cx - 55 + x * 110, cy + 60 - y * 120) for (x, y) in stroke]
            d.line(pts, fill=(34, 28, 26), width=13, joint='curve')
        d.text((cx, cy + 135), k, fill=(70, 30, 26), font=ft, anchor='mm')
    d.rectangle([20, 20, W - 20, W - 20], outline=(60, 52, 46), width=10)
    a = np.asarray(img).astype(float) / 255
    return a, a.mean(-1) * 0.6, 2.0


def t_academy_recipe():
    """An open spell book: the Levitation Draught (map 0..1 across both pages)."""
    W = 1024
    ys, xs = (np.mgrid[0:W, 0:W] + 0.5) / W
    paper = np.array((0.9, 0.83, 0.66)) * (0.85 + fbm(W, 6, 5, 451) * 0.2)[..., None]
    paper *= (1 - np.exp(-np.abs(xs - 0.5) * 30) * 0.5)[..., None]  # the spine shadow
    paper *= (1 - np.clip((np.abs(xs - 0.5) - 0.44) * 10, 0, 0.5))[..., None]
    img = Image.fromarray((np.clip(paper, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    ink = (52, 30, 22)
    red = (130, 26, 22)
    ft = _font(['FreeSerifBoldItalic.ttf', 'FreeSerifItalic.ttf'], 56)
    fb = _font(['FreeSerifItalic.ttf', 'DejaVuSerif.ttf'], 50)
    fs = _font(['FreeSerifItalic.ttf', 'DejaVuSerif.ttf'], 34)
    d.text((256, 110), 'Levitation', fill=red, font=ft, anchor='mm')
    d.text((256, 170), 'Draught', fill=red, font=ft, anchor='mm')
    steps = [('I.', 'Moonstone'), ('II.', 'Owl feather'), ('III.', 'Glowcap'), ('IV.', 'Whisper root')]
    for i, (n, s) in enumerate(steps):
        y = 290 + i * 150
        d.text((80, y), n, fill=red, font=fb, anchor='lm')
        d.text((170, y), s, fill=ink, font=fb, anchor='lm')
    d.text((256, 930), 'in this order, or else.', fill=ink, font=fs, anchor='mm')
    # right page: little sketches
    cx = 768
    d.polygon([(cx - 70, 230), (cx, 150), (cx + 70, 230), (cx, 330)], outline=ink, width=6)  # moonstone
    d.line([(cx - 90, 470), (cx + 90, 390)], fill=ink, width=6)  # feather quill
    for k in range(9):
        t = k / 8
        px, py = cx - 90 + 180 * t, 470 - 80 * t
        d.line([(px, py), (px - 10 + 25 * t, py - 40)], fill=ink, width=3)
        d.line([(px, py), (px + 25, py + 20 - 20 * t)], fill=ink, width=3)
    d.pieslice([cx - 80, 560, cx + 80, 700], 180, 360, outline=ink, width=6)  # glowcap
    d.rectangle([cx - 18, 630, cx + 18, 720], outline=ink, width=6)
    for (ox, oy) in ((-40, 600), (10, 590), (40, 615)):
        d.ellipse([cx + ox - 8, oy - 8, cx + ox + 8, oy + 8], fill=ink)
    d.line([(cx, 780), (cx - 30, 860), (cx - 60, 900)], fill=ink, width=6)  # root
    d.line([(cx, 780), (cx + 20, 870), (cx + 60, 920)], fill=ink, width=6)
    d.ellipse([cx - 30, 740, cx + 30, 800], outline=ink, width=6)
    d.text((cx, 960), 'stir widdershins, thrice', fill=ink, font=fs, anchor='mm')
    a = np.asarray(img).astype(float) / 255
    return a, fbm(W, 16, 3, 452) * 0.3, 1.0


ACADEMY_STARS = {
    'Lantern': [(0.2, 0.15), (0.32, 0.3), (0.2, 0.5), (0.08, 0.3), (0.2, 0.62), (0.2, 0.15)],
    'Raven': [(0.05, 0.4), (0.3, 0.55), (0.55, 0.5), (0.75, 0.62), (0.9, 0.55), (0.55, 0.5), (0.45, 0.25)],
    'Cat': [(0.1, 0.2), (0.4, 0.2), (0.55, 0.45), (0.5, 0.7), (0.58, 0.85), (0.45, 0.72), (0.32, 0.78), (0.4, 0.45)],
    'Crown': [(0.1, 0.3), (0.15, 0.7), (0.3, 0.45), (0.5, 0.8), (0.7, 0.45), (0.85, 0.7), (0.9, 0.3), (0.1, 0.3)],
}


def t_academy_starchart():
    """The star chart: four constellations and when they rise (map 0..1)."""
    W = 1024
    ys, xs = (np.mgrid[0:W, 0:W] + 0.5) / W
    base = np.array((0.1, 0.13, 0.28)) * (0.8 + fbm(W, 6, 5, 461) * 0.4)[..., None]
    img = Image.fromarray((np.clip(base, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    gold = (226, 190, 110)
    pale = (210, 220, 255)
    d.ellipse([30, 30, W - 30, W - 30], outline=gold, width=8)
    d.ellipse([60, 60, W - 60, W - 60], outline=gold, width=3)
    r = np.random.default_rng(462)
    for _ in range(260):
        x, y = r.integers(80, W - 80, 2)
        s = int(r.integers(1, 4))
        d.ellipse([x - s, y - s, x + s, y + s], fill=(190, 200, 240))
    ft = _font(['FreeSerifBold.ttf', 'DejaVuSerif-Bold.ttf'], 46)
    fs = _font(['FreeSerifItalic.ttf', 'DejaVuSerif.ttf'], 40)
    rise = {'Lantern': 'rises at nine', 'Raven': 'rises at ten', 'Cat': 'rises at eleven', 'Crown': 'rises at midnight'}
    spots = {'Cat': (150, 170), 'Lantern': (560, 170), 'Crown': (150, 570), 'Raven': (560, 570)}
    for name, (ox, oy) in spots.items():
        pts = [(ox + x * 300, oy + 260 - y * 260) for (x, y) in ACADEMY_STARS[name]]
        d.line(pts, fill=(140, 160, 220), width=4)
        for (x, y) in pts:
            d.ellipse([x - 11, y - 11, x + 11, y + 11], fill=pale)
        d.text((ox + 150, oy + 300), 'The ' + name, fill=gold, font=ft, anchor='mm')
        d.text((ox + 150, oy + 350), rise[name], fill=(200, 200, 220), font=fs, anchor='mm')
    a = np.asarray(img).astype(float) / 255
    return a, a.mean(-1) * 0.3, 1.0


def t_academy_clock():
    """A translucent clock face with roman numerals (map 0..1 across the disc)."""
    W = 1024
    ys, xs = (np.mgrid[0:W, 0:W] + 0.5) / W * 2 - 1
    r = np.hypot(xs, ys)
    base = np.array((0.95, 0.88, 0.66)) * (0.85 + fbm(W, 8, 4, 471) * 0.2)[..., None]
    base[r > 0.97] = (0.15, 0.12, 0.1)
    img = Image.fromarray((np.clip(base, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    ink = (30, 22, 18)
    c = W / 2
    for rr, w in ((0.93, 10), (0.66, 6), (0.62, 3), (0.12, 6)):
        d.ellipse([c - rr * c, c - rr * c, c + rr * c, c + rr * c], outline=ink, width=w)
    for i in range(60):
        a = i / 60 * 2 * math.pi
        r0 = 0.88 if i % 5 else 0.84
        d.line([(c + math.sin(a) * r0 * c, c - math.cos(a) * r0 * c), (c + math.sin(a) * 0.93 * c, c - math.cos(a) * 0.93 * c)], fill=ink, width=5 if i % 5 else 9)
    numer = ['XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI']
    ft = _font(['FreeSerifBold.ttf', 'DejaVuSerif-Bold.ttf'], 92)
    for i, s in enumerate(numer):
        a = i / 12 * 2 * math.pi
        x, y = c + math.sin(a) * 0.75 * c, c - math.cos(a) * 0.75 * c
        t = Image.new('L', (260, 140), 0)
        ImageDraw.Draw(t).text((130, 70), s, fill=255, font=ft, anchor='mm')
        t = t.rotate(-math.degrees(a), resample=Image.BICUBIC, expand=True)
        img.paste(Image.new('RGB', t.size, ink), (int(x - t.size[0] / 2), int(y - t.size[1] / 2)), t)
    # filigree between the rings
    for i in range(24):
        a = i / 24 * 2 * math.pi
        d.arc([c - 0.4 * c, c - 0.4 * c, c + 0.4 * c, c + 0.4 * c], math.degrees(a), math.degrees(a) + 8, fill=ink, width=5)
    a = np.asarray(img).astype(float) / 255
    return a, a.mean(-1) * 0.2, 1.0


TEXTURES.update({k[2:]: v for k, v in list(globals().items()) if k.startswith('t_') and callable(v)})


def t_academy_sky():
    """The enchanted ceiling: deep night blue, nebula wisps and stars (emissive, colour)."""
    W = 512
    neb = fbm(W, 3, 6, 481)
    wisp = np.clip((fbm(W, 4, 6, 482) - 0.45) * 2.5, 0, 1)
    col = np.array((0.02, 0.03, 0.09)) + neb[..., None] * np.array((0.05, 0.06, 0.16)) + wisp[..., None] * np.array((0.16, 0.1, 0.26))
    s1 = (value_noise(W, 256, 483) > 0.975).astype(float)
    s2 = (value_noise(W, 128, 484) > 0.988).astype(float)
    col += (s1 * 0.8 + s2 * 1.0)[..., None] * np.array((0.95, 0.95, 1.0))
    return np.clip(col, 0, 1), s1 * 0.1, 0.5


TEXTURES.update({k[2:]: v for k, v in list(globals().items()) if k.startswith('t_') and callable(v)})


# ---------------------------------------------------------------- zoo (chapter 'zoo')
def t_zoo_hay():
    """Straw: many thin golden stalks in random directions."""
    r = np.random.default_rng(401)
    h = np.zeros((N, N))
    ys, xs = np.mgrid[0:N, 0:N]
    for _ in range(900):
        x0, y0 = r.integers(0, N, 2)
        a = r.normal(0.25, 0.5)
        L = r.integers(30, 120)
        t = np.arange(L)
        px = (x0 + np.cos(a) * t).astype(int) % N
        py = (y0 + np.sin(a) * t).astype(int) % N
        v = r.uniform(0.5, 1.0)
        for d in (0, 1):
            h[(py + d) % N, px] = np.maximum(h[(py + d) % N, px], v * (0.7 + 0.3 * d))
    base = fbm(N, 8, 4, 402)
    v = 0.62 + h * 0.36 + base * 0.08
    alb = tint(v, (1, 0.94, 0.78))
    return alb, h * 0.8 + base * 0.2, 2.5


def t_zoo_gecko():
    """Leopard-gecko skin: warm yellow with black leopard spots and fine bumps."""
    f1, edge, cid = voronoi(N, 14, 411)
    spots = (f1 < 0.22 + 0.1 * value_noise(N, 8, 412)) & (cid > 0.35)
    bumps = value_noise(N, 128, 413)
    v = 0.92 + bumps * 0.08
    alb = tint(v, (1, 1, 1))
    alb[spots] = np.array([0.12, 0.1, 0.1])
    return alb, bumps * 0.6 + spots * 0.2, 2.0


def t_zoo_feather():
    """Soft feathers: overlapping scale rows."""
    ys, xs = np.mgrid[0:N, 0:N] / N * 16
    row = np.floor(ys)
    fx = (xs + (row % 2) * 0.5) % 1 - 0.5
    fy = ys % 1
    scale = np.clip(1 - np.hypot(fx * 1.6, (fy - 0.15) * 1.0), 0, 1)
    v = 0.88 + scale * 0.1 + fbm(N, 16, 3, 421) * 0.04
    return tint(v, (1, 1, 1)), scale * 0.6, 1.5


TEXTURES.update({k[2:]: v for k, v in list(globals().items()) if k.startswith('t_') and callable(v)})


# ================================================================ chapter 'apartment' (Home Sweet Box)
def _apt_font(size, bold=True):
    from PIL import ImageFont
    for f in ('/usr/share/fonts/opentype/inter/Inter-Black.otf' if bold else '/usr/share/fonts/opentype/inter/Inter-Medium.otf',
              '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'):
        try:
            return ImageFont.truetype(f, size)
        except Exception:
            pass
    return ImageFont.load_default()


def t_apartment_parquet():
    """Chevron / herringbone parquet: slanted planks in alternating columns."""
    ys, xs = np.mgrid[0:N, 0:N].astype(float)
    w = 64
    col = np.floor(xs / w)
    sgn = np.where(col % 2 == 0, 1.0, -1.0)
    lx = xs % w
    vv = (ys + lx * sgn) % N
    ph = 32
    pid = np.floor(vv / ph)
    fv = (vv % ph) / ph
    r = np.random.default_rng(611)
    tones = r.random((16, 64))
    tone = tones[(col % 16).astype(int), (pid % 64).astype(int)]
    grain = np.sin((vv * 0.9 + fbm(N, 8, 3, 612) * 30 + tone * 40) * 1.3) * 0.5 + 0.5
    v = 0.74 + tone * 0.2 + grain * 0.06 + fbm(N, 32, 3, 613) * 0.04
    seam = (fv < 0.05) | (fv > 0.97) | (lx < 1.5) | (lx > w - 1.5)
    v = np.where(seam, 0.42, v)
    alb = tint(v, (1, 0.95, 0.88))
    h = np.where(seam, 0.0, 0.75 + grain * 0.25)
    return alb, h, 3.0


def t_apartment_bubble():
    """Bubble wrap: hexagonal grid of shiny domes."""
    ys, xs = np.mgrid[0:N, 0:N] / N
    n = 16
    yy = ys * n * 0.866 * 2
    row = np.floor(yy)
    xx = xs * n + (row % 2) * 0.5
    fx = xx % 1 - 0.5
    fy = yy % 1 - 0.5
    d = np.hypot(fx, fy * 1.15)
    dome = np.clip(1 - d / 0.42, 0, 1) ** 0.5
    hi = np.clip(1 - np.hypot(fx + 0.12, fy + 0.15) / 0.12, 0, 1)
    v = 0.78 + dome * 0.12 + hi * 0.25
    return tint(v, (1, 1, 1)), dome, 3.0


def t_apartment_shavings():
    """Hamster bedding: pale wood shavings and paper flakes."""
    a = value_noise(N, 48, 621)
    b = value_noise(N, 96, 622)
    c = fbm(N, 8, 4, 623)
    flakes = np.clip((a - 0.45) * 4, 0, 1) * 0.6 + np.clip((b - 0.55) * 5, 0, 1) * 0.4
    curls = np.sin((a * 3 + b * 2) * 12) * 0.5 + 0.5
    v = 0.66 + flakes * 0.26 + curls * 0.06 + c * 0.06
    return tint(v, (1, 0.93, 0.8)), flakes * 0.7 + curls * 0.3, 3.0


def t_apartment_knit():
    """Chunky cable knit (blankets, the pouf)."""
    ys, xs = np.mgrid[0:N, 0:N] / N
    cols, rows = 16, 24
    fx = (xs * cols) % 1
    v_ = (ys * rows + np.abs(fx - 0.5) * 1.4) % 1
    st = np.sin(v_ * np.pi) * np.sin(fx * np.pi) ** 0.4
    v = 0.72 + st * 0.26 + fbm(N, 32, 2, 631) * 0.04
    return tint(v, (1, 1, 1)), st, 3.0


def t_apartment_subway():
    """Glossy white subway tiles (brick bond) with grey grout."""
    ys, xs = np.mgrid[0:N, 0:N] / N
    rows = 16
    yr = ys * rows
    row = np.floor(yr)
    xr = xs * 4 + (row % 2) * 0.5
    fx, fy = xr % 1, yr % 1
    edge = np.minimum(np.minimum(fx * 2, (1 - fx) * 2), np.minimum(fy, 1 - fy))
    grout = (fy < 0.06) | (fx < 0.015)
    v = 0.93 + fbm(N, 16, 3, 641) * 0.05 + np.clip(edge * 6, 0, 1) * 0.03
    v = np.where(grout, 0.6, v)
    h = np.where(grout, 0, np.clip(edge * 8, 0, 1))
    return tint(v, (1, 1, 1)), h, 2.5


def t_apartment_hex():
    """Hexagon floor tiles (bathroom): Voronoi of two offset lattices (tileable)."""
    ys, xs = np.mgrid[0:N, 0:N].astype(float)
    w, h = N / 8, N / 5
    pts = [(i * w, j * h) for i in range(8) for j in range(5)] + [((i + 0.5) * w, (j + 0.5) * h) for i in range(8) for j in range(5)]
    best = np.full(xs.shape, 1e9)
    second = np.full(xs.shape, 1e9)
    tid = np.zeros(xs.shape)
    for k, (px, py) in enumerate(pts):
        dx = (xs - px + N / 2) % N - N / 2
        dy = (ys - py + N / 2) % N - N / 2
        d = np.hypot(dx, dy * 1.1)
        closer = d < best
        second = np.where(closer, best, np.minimum(second, d))
        tid = np.where(closer, (k * 7 % 5) / 5, tid)
        best = np.where(closer, d, best)
    edge = second - best
    grout = edge < 3.5
    v = 0.84 + tid * 0.1 + fbm(N, 16, 3, 651) * 0.05
    v = np.where(grout, 0.45, v)
    hh = np.where(grout, 0, np.clip(edge / 12, 0, 1))
    return tint(v, (1, 1, 1)), hh, 2.5


def _apt_canvas(bg):
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (N, N), bg)
    return im, ImageDraw.Draw(im)


def _apt_out(im, hscale=0.15):
    a = np.asarray(im).astype(float) / 255
    g = a.mean(-1)
    return a, g * hscale + fbm(N, 16, 3, 660) * 0.1, 1.0


def t_apartment_leaflet():
    """The flat-pack instruction leaflet (4 steps, a little worried stick couple)."""
    im, d = _apt_canvas((246, 244, 236))
    ink = (30, 30, 34)
    d.rectangle([10, 10, N - 11, N - 11], outline=ink, width=4)
    d.text((26, 18), 'KLÖPSBØRG', font=_apt_font(44), fill=ink)
    d.text((330, 52), 'step shelf  x1', font=_apt_font(22, False), fill=ink)
    for i, (x, y) in enumerate([(20, 80), (266, 80), (20, 300), (266, 300)]):
        d.rectangle([x, y, x + 226, y + 206], outline=ink, width=3)
        d.text((x + 10, y + 4), str(i + 1), font=_apt_font(52), fill=ink)
    # 1: two dowels into holes
    for k in range(2):
        x = 100 + k * 70
        d.rounded_rectangle([x, 120, x + 22, 200], radius=8, outline=ink, width=4)
        for yy in range(130, 196, 12):
            d.line([x + 3, yy, x + 19, yy + 4], fill=ink, width=2)
        d.polygon([(x + 4, 212), (x + 18, 212), (x + 11, 228)], fill=ink)
        d.ellipse([x - 2, 236, x + 24, 252], outline=ink, width=4)
    d.text((140, 250), '2x', font=_apt_font(30), fill=ink)
    # 2: two cam screws
    for k in range(2):
        x = 330 + k * 70
        d.ellipse([x - 6, 116, x + 30, 140], outline=ink, width=4)
        d.rectangle([x + 6, 140, x + 18, 220], outline=ink, width=4)
        for yy in range(146, 216, 10):
            d.line([x + 6, yy, x + 18, yy + 6], fill=ink, width=2)
    d.text((380, 250), '2x', font=_apt_font(30), fill=ink)
    # 3: allen key, turning arrow
    d.line([60, 360, 60, 470, 150, 470], fill=ink, width=14, joint='curve')
    d.arc([120, 330, 220, 430], 200, 520, fill=ink, width=5)
    d.polygon([(206, 336), (226, 344), (210, 360)], fill=ink)
    # 4: two stick figures, one tall one short, a heart, the shelf
    d.rectangle([300, 420, 380, 490], outline=ink, width=4)
    d.line([300, 455, 380, 455], fill=ink, width=3)
    for (x, hgt) in ((410, 120), (455, 100)):
        top = 492 - hgt
        d.ellipse([x - 12, top, x + 12, top + 24], outline=ink, width=4)
        d.line([x, top + 24, x, 470], fill=ink, width=4)
        d.line([x, 470, x - 12, 492], fill=ink, width=4)
        d.line([x, 470, x + 12, 492], fill=ink, width=4)
        d.line([x - 16, top + 50, x + 16, top + 40], fill=ink, width=4)
    d.polygon([(432, 352), (422, 340), (432, 332), (442, 340)], fill=(200, 40, 60))
    return _apt_out(im)


def t_apartment_poster_band():
    """Gig poster: 'THE VELVET COFFINS' — moon, bats, castle."""
    im, d = _apt_canvas((22, 18, 28))
    d.ellipse([140, 70, 372, 302], fill=(232, 222, 200))
    d.ellipse([196, 70, 412, 286], fill=(22, 18, 28))
    for (x, y, s) in ((120, 150, 1.0), (350, 110, 0.8), (300, 230, 0.6), (180, 260, 0.7)):
        pts = [(0, 0), (-20, -10), (-40, -4), (-30, 6), (-14, 4), (0, 14), (14, 4), (30, 6), (40, -4), (20, -10)]
        d.polygon([(x + px * s * 1.4, y + py * s * 1.4) for px, py in pts], fill=(10, 8, 12))
    d.polygon([(40, 400), (90, 330), (110, 360), (140, 300), (170, 360), (200, 340), (230, 400), (290, 360), (330, 400), (380, 320), (420, 400), (470, 360), (480, 400)], fill=(8, 6, 10))
    d.rectangle([0, 398, N, N], fill=(8, 6, 10))
    f = _apt_font(48)
    d.text((N // 2, 432), 'THE VELVET', font=f, fill=(196, 40, 70), anchor='mm')
    d.text((N // 2, 478), 'COFFINS', font=f, fill=(196, 40, 70), anchor='mm')
    d.text((N // 2, 30), 'LIVE  ·  FRI 13TH', font=_apt_font(26, False), fill=(200, 190, 210), anchor='mm')
    return _apt_out(im)


def t_apartment_poster_movie():
    """B-movie poster: 'ATTACK OF THE 50FT HAMSTER'."""
    im, d = _apt_canvas((236, 200, 120))
    for i in range(12):
        a0 = i * 30
        d.pieslice([-200, -200, N + 200, N + 200], a0, a0 + 15, fill=(226, 120, 60))
    d.ellipse([130, 140, 390, 380], fill=(196, 140, 80))
    d.ellipse([110, 140, 190, 210], fill=(196, 140, 80))
    d.ellipse([330, 140, 410, 210], fill=(196, 140, 80))
    d.ellipse([170, 300, 350, 400], fill=(250, 238, 220))
    d.ellipse([200, 220, 236, 256], fill=(20, 16, 16))
    d.ellipse([286, 220, 322, 256], fill=(20, 16, 16))
    d.ellipse([248, 276, 274, 294], fill=(230, 110, 130))
    d.rectangle([0, 400, N, N], fill=(30, 26, 40))
    d.text((N // 2, 30), 'ATTACK OF THE', font=_apt_font(40), fill=(40, 20, 20), anchor='mm')
    d.text((N // 2, 440), '50 FT HAMSTER', font=_apt_font(50), fill=(250, 220, 90), anchor='mm')
    d.text((N // 2, 488), 'he ate the whole city. then the reel.', font=_apt_font(20, False), fill=(220, 210, 230), anchor='mm')
    return _apt_out(im)


def t_apartment_photo():
    """Their first framed photo: two silhouettes under a full moon (one tall and spiky, one with long hair)."""
    im, d = _apt_canvas((40, 30, 60))
    for y in range(N):
        k = y / N
        d.line([0, y, N, y], fill=(int(60 + 150 * k), int(40 + 80 * k), int(90 + 60 * (1 - k))))
    d.ellipse([300, 60, 440, 200], fill=(250, 240, 220))
    d.rectangle([0, 400, N, N], fill=(18, 14, 24))
    ink = (14, 10, 18)
    # Nico (taller, spiky hair) and Eileen (shorter, long hair), holding hands
    d.ellipse([170, 190, 230, 250], fill=ink)
    d.polygon([(172, 205), (180, 170), (190, 200), (200, 160), (210, 198), (222, 168), (228, 206)], fill=ink)
    d.rounded_rectangle([168, 245, 232, 400], radius=20, fill=ink)
    d.ellipse([272, 222, 326, 276], fill=ink)
    d.polygon([(268, 240), (330, 240), (338, 330), (262, 330)], fill=ink)
    d.rounded_rectangle([270, 270, 328, 400], radius=18, fill=ink)
    d.line([232, 320, 270, 320], fill=ink, width=12)
    d.polygon([(251, 290), (241, 278), (251, 270), (261, 278)], fill=(220, 50, 80))
    return _apt_out(im, 0.05)


def t_apartment_vinyl():
    """A record sleeve wall: four square covers."""
    im, d = _apt_canvas((20, 20, 24))
    cols = [((120, 20, 40), (230, 230, 230)), ((20, 20, 20), (180, 40, 200)), ((220, 210, 200), (20, 20, 20)), ((40, 60, 120), (240, 200, 80))]
    for i, (bg, fg) in enumerate(cols):
        x0, y0 = (i % 2) * 256, (i // 2) * 256
        d.rectangle([x0 + 6, y0 + 6, x0 + 250, y0 + 250], fill=bg)
        if i == 0:
            d.ellipse([x0 + 60, y0 + 60, x0 + 196, y0 + 196], outline=fg, width=10)
        elif i == 1:
            for k in range(6):
                d.line([x0 + 30, y0 + 40 + k * 32, x0 + 226, y0 + 60 + k * 20], fill=fg, width=6)
        elif i == 2:
            d.polygon([(x0 + 128, y0 + 40), (x0 + 210, y0 + 210), (x0 + 46, y0 + 210)], outline=fg, width=8)
        else:
            d.text((x0 + 128, y0 + 128), '♥', font=_apt_font(140), fill=fg, anchor='mm')
    return _apt_out(im, 0.1)


TEXTURES.update({k[2:]: v for k, v in list(globals().items()) if k.startswith('t_') and callable(v)})


def t_beach_packed():
    """Packed wet sand (sandcastle walls): grains, little pits, faint trowel layers."""
    ys, xs = np.mgrid[0:N, 0:N] / N
    grains = value_noise(N, 256, 560)
    pits = (value_noise(N, 64, 561) > 0.88).astype(float) * value_noise(N, 128, 562)
    layers = np.sin((ys * 5 + fbm(N, 4, 3, 563) * 0.4) * 2 * np.pi) * 0.5 + 0.5
    blot = fbm(N, 6, 5, 564)
    v = 0.8 + grains * 0.08 + layers * 0.05 + blot * 0.1 - pits * 0.18
    alb = tint(v, (1, 0.97, 0.9))
    return alb, grains * 0.4 + blot * 0.4 - pits * 0.6 + layers * 0.15, 2.5


TEXTURES.update({k[2:]: v for k, v in list(globals().items()) if k.startswith('t_beach_') and callable(v)})


# ================================================================ chapter 'blueprint' (finale)
def t_blueprint_sheet():
    """Cyanotype plan paper: fine grid, wall outlines, door arcs, dimension lines and a coffee ring."""
    ys, xs = np.mgrid[0:N, 0:N] / N
    paper = fbm(N, 8, 5, 600)
    base = np.array([0.13, 0.33, 0.62]) * (0.9 + paper[..., None] * 0.18)
    ink = np.zeros((N, N))
    g1 = (np.minimum(xs * 32 % 1, 1 - xs * 32 % 1) < 0.03) | (np.minimum(ys * 32 % 1, 1 - ys * 32 % 1) < 0.03)
    g2 = (np.minimum(xs * 8 % 1, 1 - xs * 8 % 1) < 0.02) | (np.minimum(ys * 8 % 1, 1 - ys * 8 % 1) < 0.02)
    ink = np.maximum(ink, g1 * 0.18)
    ink = np.maximum(ink, g2 * 0.35)
    def rect(x0, y0, x1, y1, w=0.008):
        return (((np.abs(xs - x0) < w) | (np.abs(xs - x1) < w)) & (ys > y0 - w) & (ys < y1 + w)) | (((np.abs(ys - y0) < w) | (np.abs(ys - y1) < w)) & (xs > x0 - w) & (xs < x1 + w))
    walls = rect(0.1, 0.12, 0.62, 0.55, 0.01) | rect(0.62, 0.12, 0.9, 0.4, 0.01) | rect(0.1, 0.55, 0.45, 0.88, 0.01)
    ink = np.maximum(ink, walls * 1.0)
    for (cx, cy, r) in ((0.3, 0.55, 0.08), (0.62, 0.3, 0.07)):
        d = np.hypot(xs - cx, ys - cy)
        arc = (np.abs(d - r) < 0.004) & (xs > cx) & (ys < cy)
        ink = np.maximum(ink, arc * 0.8)
    dim = (np.abs(ys - 0.06) < 0.003) & (xs > 0.1) & (xs < 0.62)
    ticks = ((np.abs(xs - 0.1) < 0.003) | (np.abs(xs - 0.62) < 0.003)) & (np.abs(ys - 0.06) < 0.02)
    dim2 = (np.abs(xs - 0.95) < 0.003) & (ys > 0.12) & (ys < 0.4)
    ink = np.maximum(ink, (dim | ticks | dim2) * 0.75)
    alb = base * (1 - ink[..., None]) + np.array([0.9, 0.94, 1.0]) * ink[..., None]
    d = np.hypot(xs - 0.78, ys - 0.72)
    ring = np.exp(-((d - 0.1) * 90) ** 2) * 0.55 + (d < 0.1) * 0.12 * fbm(N, 16, 3, 601)
    alb = alb * (1 - ring[..., None]) + np.array([0.32, 0.22, 0.12]) * ring[..., None]
    return np.clip(alb, 0, 1), ink * 0.4 + paper * 0.2, 1.5


def t_blueprint_osb():
    """OSB board (oriented strand board) for floors and sheathing."""
    r = np.random.default_rng(610)
    img = np.full((N, N), 0.72)
    for _ in range(900):
        x, y = r.integers(0, N, 2)
        L_, W = r.integers(18, 60), r.integers(5, 12)
        v = r.uniform(0.55, 0.95)
        img[y:y + W, x:x + L_] = v
    img = img * (0.9 + fbm(N, 16, 3, 611) * 0.1)
    alb = tint(img, (0.95, 0.8, 0.58))
    return alb, img * 0.6, 2.0


def t_blueprint_wallpaper():
    """Their future living room: deep plum stripes with tiny gold moths."""
    ys, xs = np.mgrid[0:N, 0:N] / N
    stripe = (np.sin(xs * 16 * np.pi) > 0.6)
    alb = np.zeros((N, N, 3)) + np.array([0.26, 0.12, 0.24])
    alb[stripe] = [0.3, 0.15, 0.28]
    fx, fy = (xs * 4) % 1 - 0.5, (ys * 4 + 0.5 * (np.floor(xs * 4) % 2)) % 1 - 0.5
    wing = ((np.abs(fx) * 1.3 + np.abs(fy + 0.05 * np.sign(fx)) * 2.2) < 0.12) & (np.abs(fx) > 0.012)
    alb[wing] = [0.78, 0.62, 0.32]
    alb *= 0.9 + fbm(N, 16, 2, 620)[..., None] * 0.1
    return np.clip(alb, 0, 1), wing * 0.3, 1.0


TEXTURES.update({k[2:]: v for k, v in list(globals().items()) if k.startswith('t_blueprint_') and callable(v)})


# ================================================================ chapter: graveyard
def t_graveyard_moss():
    """Weathered stone with moss in the cracks (colour)."""
    f1, edge, cid = voronoi(N, 6, 501)
    base = 0.55 + cid * 0.15 + fbm(N, 16, 4, 502) * 0.15
    moss = np.clip((fbm(N, 5, 5, 503) - 0.48) * 4, 0, 1) * (0.5 + 0.5 * (edge < 0.08))
    col = np.stack([base, base * 0.98, base * 1.02], -1)
    col = col * (1 - moss[..., None]) + moss[..., None] * np.array([0.22, 0.36, 0.16]) * (0.8 + fbm(N, 32, 3, 504)[..., None] * 0.4)
    col[edge < 0.03] *= 0.55
    return np.clip(col, 0, 1), np.clip(edge * 4, 0, 1) * 0.7 + moss * 0.3, 3.0


def t_graveyard_sheet():
    """Old sheet music: staves, notes, a title (map 0..1)."""
    W = 512
    base = np.array((0.88, 0.82, 0.66)) * (0.85 + fbm(W, 6, 5, 511) * 0.2)[..., None]
    img = Image.fromarray((np.clip(base, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    ink = (40, 28, 24)
    ft = _font(['FreeSerifBoldItalic.ttf', 'DejaVuSerif-Bold.ttf'], 34)
    d.text((W // 2, 40), 'Nocturne for the Dead', fill=ink, font=ft, anchor='mm')
    r = np.random.default_rng(512)
    for s in range(4):
        y0 = 100 + s * 100
        for k in range(5):
            d.line([(30, y0 + k * 10), (W - 30, y0 + k * 10)], fill=ink, width=2)
        for x in range(60, W - 40, 34):
            y = y0 + int(r.integers(-2, 9)) * 5
            d.ellipse([x - 7, y - 5, x + 7, y + 5], fill=ink)
            d.line([(x + 6, y), (x + 6, y - 32)], fill=ink, width=2)
    return np.asarray(img).astype(float) / 255, fbm(W, 16, 3, 513) * 0.3, 1.0


TEXTURES.update({k[2:]: v for k, v in list(globals().items()) if k.startswith('t_') and callable(v)})

"""Kachelbare Flächen der Grube: gebrochener Fels (3,2 m je Kachel) und Sohle aus Grus, Lehm und Kohlebrocken (2,4 m je Kachel).
Alles aus einem Höhenfeld gerechnet: Farbe mit Kantenabrieb und Schmutz in den Fugen, dazu ein Relief als Normalenbild.
  python3 waende.py <Zielordner>"""
import sys, numpy as np
from PIL import Image
from scipy.spatial import cKDTree
import numba as nb
N = 2048
fx = np.fft.fftfreq(N)[:, None]; fy = np.fft.rfftfreq(N)[None]; X, Y = np.meshgrid(np.arange(N, dtype=np.float32), np.arange(N, dtype=np.float32))
sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def blur(A, sx, sy=None): sy = sy or sx; return np.fft.irfft2(np.fft.rfft2(A) * np.exp(-2 * np.pi ** 2 * ((fy * sx) ** 2 + (fx * sy) ** 2)), s=A.shape).astype(np.float32)
def rausch(sx, sy, seed, okt=1):
    r = np.zeros((N, N), np.float32); g = np.random.default_rng(seed)
    for k in range(okt): a = blur(g.standard_normal((N, N)).astype(np.float32), sx / 2 ** k, sy / 2 ** k); r += a / a.std() * 0.55 ** k
    return r / r.std()
def zellen(n, seed, warp, wf, sy=1.0, ret=2):
    """Voronoi, in beiden Richtungen nahtlos; sy staucht die Höhe (liegende Platten)"""
    g = np.random.default_rng(seed); wx = (X + warp * rausch(wf, wf, seed + 6, 2)) % N; wy = ((Y + warp * rausch(wf, wf, seed + 7, 2)) % N) * sy; K = np.stack([g.uniform(0, N, n), g.uniform(0, N * sy, n)], 1)
    d, i = cKDTree(K, boxsize=(N, N * sy)).query(np.stack([wx, np.minimum(wy, N * sy - 1e-3)], -1), k=2, workers=1); i0 = i[..., 0]; h = lambda a, L: (a + L / 2) % L - L / 2
    return (d[..., 1] - d[..., 0]).astype(np.float32), i0, h(wx - K[i0, 0], N).astype(np.float32), h(wy - K[i0, 1], N * sy).astype(np.float32)
def farbe(t, st):
    p = [s[0] for s in st]; c = np.array([[int(s[1][k:k + 2], 16) / 255 for k in (1, 3, 5)] for s in st]); return np.stack([np.interp(t, p, c[:, k]) for k in range(3)], -1).astype(np.float32)
def raus(ziel, name, C, H, st, fl=.8):
    """Farbe und Relief in 2048 (PC) und 1024 (Quest, _mobil)."""
    klein = lambda A: A.reshape(N // 2, 2, N // 2, 2, -1).mean((1, 3)); voll = blur(H, fl); pic = lambda A, z, q: Image.fromarray(np.clip(np.clip(A, 0, 1) * 255 + .5 + (0 if 'Relief' in z else np.random.default_rng(1).uniform(-1.2, 1.2, A.shape)), 0, 255).astype('u1')).save(f'{ziel}/EH_{name}{z}.jpg', quality=q, **({} if 'Relief' in z else dict(subsampling=0, optimize=True)))   # Farbe mit feinem Korn und ohne Unterabtastung: sonst zeigen sich im Dunkeln die 8 × 8-Blöcke
    for z, h, c, k, q in (('_mobil', klein(voll)[..., 0], klein(C), st, 88), ('', voll, C, st * 1.8, 86)):
        dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; n = np.stack([-dx, dy, np.ones_like(dx)], 2); n /= np.linalg.norm(n, axis=2, keepdims=True)
        pic(c, z, 95 if z else 93); pic(n * .5 + .5, '_Relief' + z, q); print(name + z, 'Mittel', c.mean((0, 1)).round(3), 'Neigung', np.abs(dx).mean().round(3))
def mische(C, F, a): return C * (1 - a[..., None]) + F * a[..., None]


def fels(ziel):
    g = np.random.default_rng(31); H = 0.9 * rausch(210, 150, 1, 3)
    # große, flach geneigte Bruchplatten, darin kleinere Schalen; Kanten liegen in Stufen
    e, i, dx, dy = zellen(330, 11, 6, 16, 1.5); m = i.max() + 1; nei = g.normal(0, 1, (m, 2)); st = g.normal(0, 1, m)[i]; pl = np.clip(nei[i, 0] * dx / 68 + nei[i, 1] * dy / 68, -1.7, 1.7)
    e2, i2, dx2, dy2 = zellen(3000, 12, 3, 9, 1.3); m2 = i2.max() + 1; nei2 = g.normal(0, 1, (m2, 2)); pl2 = np.clip(nei2[i2, 0] * dx2 / 21 + nei2[i2, 1] * dy2 / 21, -1.6, 1.6); fein = sm(rausch(120, 90, 13, 2), -.5, .7)
    H += 2.6 * pl + 1.5 * st + fein * (0.95 * pl2 + 0.35 * g.normal(0, 1, m2)[i2])
    lage = sm(rausch(520, 9, 14) + .25 * rausch(90, 20, 15), 1.75, 2.35); H -= 1.5 * lage                                   # Schichtfugen
    ek, ik, _, _ = zellen(13, 16, 15, 13); ek2, _, _, _ = zellen(52, 17, 9, 10); br = sm(rausch(160, 160, 18, 2), -.4, .9)
    riss = np.maximum(1 - sm(ek, 1.0, 5 + 6 * br), .7 * (1 - sm(ek2, 1.0, 5.0)) * sm(rausch(170, 170, 19), .1, .8)); H -= 3.4 * riss       # Klüfte
    pick = np.zeros((N, N), np.float32)
    for _ in range(150):                                                                                                    # Hackenspuren in Scharen
        cx, cy, a = g.uniform(0, N), g.uniform(0, N), g.uniform(1.0, 2.1)
        for k in range(g.integers(2, 6)):
            px, py, l, b = cx + k * g.uniform(24, 40) + g.normal(0, 5), cy + g.normal(0, 16), g.uniform(38, 80), g.uniform(3.4, 6); R = int(l * .62) + 8; xi = np.arange(int(px) - R, int(px) + R); yi = np.arange(int(py) - R, int(py) + R); u0 = xi[None] - px; v0 = yi[:, None] - py; u = (u0 * np.cos(a) + v0 * np.sin(a)) / l; w = (-u0 * np.sin(a) + v0 * np.cos(a)) / (b * (.45 + .9 * np.clip(u + .5, 0, 1)))
            q = np.exp(-w ** 2) * sm(u, -.55, -.35) * (1 - sm(u, .36, .5)); ix = np.ix_(yi % N, xi % N); pick[ix] = np.maximum(pick[ix], q)
    H -= 1.7 * pick; korn = rausch(2.6, 2.6, 20, 2); H += .20 * korn + .30 * rausch(9, 8, 21, 2)
    hohl = blur(H, 13) - H; hohl2 = blur(H, 46) - H; grat = np.clip(-(blur(H, 3.5) - H) * -1, -1.5, 1.5)
    t = .47 + .060 * rausch(260, 170, 22, 3) + .018 * st + .026 * pl + fein * .022 * pl2 + .030 * korn - .034 * np.clip(hohl, -1.6, 3) - .012 * np.clip(hohl2, -3, 4) + .070 * np.clip(grat, -1, 1.4) - .16 * riss + .10 * pick - .10 * lage
    C = farbe(t, [(0, '#16151a'), (.22, '#34333a'), (.42, '#5b5a62'), (.60, '#85827f'), (.78, '#b0a99c'), (1, '#ded3bf')])
    # Rostbraune Wasserfahnen, Kohlenlinsen mit Glanz, feine Goldadern
    fahne = sm(rausch(120, 380, 23, 2) + .4 * rausch(40, 260, 24) + .25 * rausch(12, 60, 32), .7, 2.7); C = mische(C, C * np.array([1.02, .90, .78], np.float32), fahne * .5)
    linse = sm(rausch(190, 30, 25, 3) + .22 * rausch(18, 9, 29) + .3 * np.clip(pl, -1, 1), 2.15, 2.55); _, ig, gx, gy = zellen(5200, 26, 4, 12); gl = g.uniform(0, 1, ig.max() + 1)[ig]; K = farbe(.12 + .5 * gl ** 3 + .1 * np.clip(gx + gy, -20, 20) / 20, [(0, '#2c2b30'), (.4, '#3f3e47'), (1, '#8d93a8')]); C = mische(C, K, linse); H += linse * (gl - .8)
    _ = 0; eg, _, _, _ = zellen(70, 27, 12, 11); ad = eg / 260; wo = sm(rausch(150, 130, 28, 2), 1.75, 2.35); gold = (1 - sm(ad, .006, .026)) * wo * (.45 + .35 * sm(korn, -.6, 1.2)); hof = (1 - sm(ad, .02, .12)) * wo; C = mische(C, C * np.array([.62, .5, .42], np.float32), hof * .5); C = mische(C, farbe(.5 + .28 * korn, [(0, '#5c4326'), (.5, '#a8854e'), (1, '#dcc692')]), gold); H += .12 * gold   # Erz liegt bündig im Stein
    raus(ziel, 'Fels', C, H, .30)


@nb.njit(cache=True)
def brocken(H, F, T, x, y, r, e, a, hh, ton, art, ecken, nx, ny):
    """kantiges Steinchen: Vieleck mit schräger Oberseite und gefasten Rändern"""
    R = int(r * 1.35) + 2; ca, sa = np.cos(a), np.sin(a); n = len(ecken); h0 = H[int(y) % N, int(x) % N]
    for j in range(-R, R + 1):
        for i in range(-R, R + 1):
            u, v = (i * ca + j * sa) / r, (-i * sa + j * ca) / (r * e); m = -9.
            for k in range(n): w = 6.2831853 * k / n; m = max(m, (u * np.cos(w) + v * np.sin(w)) / ecken[k])
            if m < 1:
                h = h0 * .5 + hh * (min(1.0, (1 - m) * 2.6) * (.85 + .28 * (u * nx + v * ny))); px, py = int(x + i) % N, int(y + j) % N
                if h > H[py, px]: H[py, px] = h; F[py, px] = art; T[py, px] = ton * (.80 + .20 * min(1.0, (1 - m) * 4)) + .10 * (u * nx + v * ny)


def boden(ziel):
    g = np.random.default_rng(47); feucht = rausch(230, 230, 41, 3); H = (.55 * rausch(150, 150, 42, 3) + .16 * rausch(14, 14, 43, 2) + .07 * rausch(3, 3, 44)).astype(np.float64); F = np.zeros((N, N), np.int64); T = np.zeros((N, N)); dicht = sm(rausch(170, 170, 45, 2), -.9, 1.0)
    G0 = H.copy(); ek, _, _, _ = zellen(420, 46, 14, 24); trock = (1 - sm(ek, .8, 4.2)) * sm(-feucht, .1, .9); H -= .5 * trock
    def streu(n, r0, r1, art, ho, p=1.6):
        o = 0
        while o < n:
            x, y = g.random(2) * N
            if g.random() > dicht[int(y), int(x)] ** p + .06: continue
            r = r0 + (r1 - r0) * g.random() ** 2.4; brocken(H, F, T, x, y, r, g.uniform(.6, 1), g.uniform(0, 6.3), ho * r ** .62 * g.uniform(.6, 1.1), g.uniform(.32, 1), art, g.uniform(.72, 1.1, g.integers(5, 9)), g.normal(0, .8), g.normal(0, .8)); o += 1
    streu(3200, 3, 9, 1, .15); streu(3600, 3, 10, 2, .16); streu(900, 9, 24, 1, .15); streu(520, 9, 30, 2, .16); streu(170, 24, 52, 1, .13, .6); streu(300, 4, 11, 3, .15); streu(14, 60, 105, 1, .07, .3)
    span = np.zeros((N, N))
    H = H.astype(np.float32); korn = rausch(2.2, 2.2, 48, 2); lehm = .42 + .045 * rausch(90, 90, 49, 4) + .050 * korn + .04 * rausch(12, 12, 50) - .10 * trock
    C = farbe(lehm, [(0, '#141112'), (.3, '#3a322e'), (.5, '#5c5048'), (.7, '#857668'), (1, '#b8a892')]); C = mische(C, C * np.array([.40, .42, .48], np.float32), sm(rausch(62, 62, 51, 3) + .75 * rausch(17, 17, 52, 2) + .45 * korn, .5, 2.6) * .42)   # Kohlenstaubfelder
    st = np.clip(T + .05 * korn, 0, 1.2); S1 = farbe(st * .8 + .05, [(0, '#1a191b'), (.35, '#3e3a39'), (.7, '#655e57'), (1, '#8a8072')]); S2 = farbe(st ** 2.2, [(0, '#0a0a0d'), (.4, '#1f1f26'), (.8, '#50535f'), (1, '#a6adc2')]); S3 = farbe(st, [(0, '#5a2e12'), (.5, '#c07a30'), (1, '#ffd884')])
    for k, S in ((1, S1), (2, S2), (3, S3)): C = np.where((F == k)[..., None], S, C)
    hohl = np.clip(blur(H, 9) - H, -.6, 1.6); C *= (1 - .42 * np.clip(hohl, 0, 1.2) + .16 * np.clip(-hohl, 0, .6))[..., None]; na = sm(feucht, .9, 1.9)[..., None] * (F == 0)[..., None]; C = C * (1 - .12 * na)
    raus(ziel, 'Boden', C, H, 1.05)


if __name__ == '__main__': fels(sys.argv[1]); boden(sys.argv[1])

"""Kachelbare Feinstruktur des Wiesenbodens (3,5 m je Kachel): Halme, Kleeblätter, Krümel, Kiesel.
Farbe: Faktor auf die gemalte Bodentextur (Mittel 0,526, das Spiel rechnet ×1,9). Dazu ein Relief als Normalenbild.
  python3 boden.py <Zielordner>"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
import numba as nb
N = 2048; rng = np.random.default_rng(4711)

@nb.njit(cache=True)
def halm(H, C, x, y, a, b, L, w, h0, h1, c0, c1, kr):
    """gebogener Halm: Mittelrippe hell, Kanten dunkel, steigt von h0 auf h1; nur wo er oben liegt, wird gemalt"""
    n = int(L * 1.6)
    for i in range(n):
        t = i / n; ang = a + b * t; x += np.cos(ang) * L / n; y += np.sin(ang) * L / n; br = w * (1 - t) ** 0.7 * min(1.0, 0.45 + t * 3); nx, ny = -np.sin(ang), np.cos(ang); m = int(br * 1.6) + 1
        for k in range(-m, m + 1):
            q = k / m; px = int(np.floor(x + nx * q * br)) % N; py = int(np.floor(y + ny * q * br)) % N; h = h0 + (h1 - h0) * (1 - (1 - t) ** 2) + 0.16 * (1 - q * q) * kr
            if h > H[py, px]:
                H[py, px] = h; s = 0.80 + 0.20 * (1 - q * q) + 0.10 * np.exp(-(q / 0.18) ** 2)
                for c in range(3): C[py, px, c] = (c0[c] + (c1[c] - c0[c]) * t) * s

@nb.njit(cache=True)
def blob(H, C, x, y, r, e, a, h0, hh, col, ker):
    """flacher Kiesel oder Krümel; ker > 0: Kleeblatt mit Kerbe und heller Zeichnung"""
    R = int(r * 1.3) + 2; ca, sa = np.cos(a), np.sin(a)
    for j in range(-R, R + 1):
        for i in range(-R, R + 1):
            u, v = (i * ca + j * sa) / r, (-i * sa + j * ca) / (r * e); d = np.sqrt(u * u + v * v); th = np.arctan2(v, u); g = 1 - ker * np.exp(-(th / 0.42) ** 2)
            if d < g:
                q = d / g; h = h0 + hh * np.sqrt(max(0.0, 1 - q * q)); px, py = int(x + i) % N, int(y + j) % N
                if h > H[py, px]:
                    H[py, px] = h; s = 0.82 + 0.24 * np.sqrt(1 - q * q)
                    if ker > 0: s += 0.13 * np.exp(-((q - 0.6) / 0.10) ** 2)
                    for c in range(3): C[py, px, c] = col[c] * s

def rausch(o, s):
    r = np.zeros((N, N)); 
    for k in range(o): r += nd.gaussian_filter(rng.standard_normal((N, N)), s / 2 ** k, mode='wrap') * (s / 2 ** k) * 0.62 ** k
    return r / r.std()

def bau(ziel):
    g, f = rausch(4, 60), rausch(3, 5); H = 0.05 * g + 0.045 * f; k = np.clip(0.74 + 0.05 * g + 0.075 * f, 0.4, 1.1); C = np.stack([k * 1.04, k * 0.98, k * 0.86], 2)
    G = lambda *c: np.array(c, float)
    for _ in range(5200): blob(H, C, *(rng.random(2) * N), rng.uniform(2.5, 9), rng.uniform(.6, 1), rng.uniform(0, 6.3), H.mean() + rng.uniform(0, .08), rng.uniform(.05, .13), G(.86, .78, .66) * rng.uniform(.75, 1.15), 0.)
    for _ in range(300): blob(H, C, *(rng.random(2) * N), rng.uniform(9, 22), rng.uniform(.6, .95), rng.uniform(0, 6.3), .08, rng.uniform(.14, .26), G(1.12, 1.1, 1.06) * rng.uniform(.8, 1.12), 0.)
    dicht = lambda: (lambda p: p)(rng.random(2) * N)
    for lage in range(3):
        for _ in range(15000):
            x, y = dicht()
            if g[int(y) % N, int(x) % N] < -1.1 and rng.random() < .75: continue
            t = rng.uniform(.80, 1.12) * (0.86 + 0.09 * lage); gelb = rng.random() < .10
            c0, c1 = (G(.98, .90, .60) * t * .8, G(1.22, 1.10, .74) * t) if gelb else (G(.62, .72, .58) * t, G(1.02, 1.12, .84) * t)
            halm(H, C, x, y, rng.uniform(0, 6.283), rng.uniform(-.9, .9), rng.uniform(34, 92), rng.uniform(2.2, 4.8), .05 + .09 * lage, .30 + .16 * lage + rng.uniform(0, .12), c0, c1, 1.)
        for _ in range(130):
            x, y = dicht(); a0, r, tn = rng.uniform(0, 6.3), rng.uniform(9, 15), rng.uniform(.9, 1.12)
            for b in range(3): a = a0 + b * 2.0944; blob(H, C, x + np.cos(a) * r * .95, y + np.sin(a) * r * .95, r, .92, a, .30 + .15 * lage, .07, G(.74, .98, .70) * tn, .42)
    # Schatten in den Lücken, dann auf das gewünschte Mittel bringen
    tief = np.clip((nd.gaussian_filter(H, 9, mode='wrap') - H) * 1.9, 0, .5); C *= (1 - tief)[..., None]
    klein = lambda A: A.reshape(N // 2, 2, N // 2, 2, -1).mean((1, 3)); C2 = klein(C); C2 = np.clip(C2, 0, 2); m = C2.mean((0, 1)); C2 = .526 + (C2 / m - 1) * .526 * .80; C2 = np.clip(C2 * (.526 / C2.mean((0, 1))), 0, 1)
    h = klein(nd.gaussian_filter(H, 1.1, mode='wrap'))[..., 0]; st = 7.5; dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * st; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * st
    n = np.stack([-dx, dy, np.ones_like(dx)], 2); n /= np.linalg.norm(n, axis=2, keepdims=True)
    Image.fromarray((C2 * 255 + .5).astype('u1')).save(ziel + '/MH_Boden.jpg', quality=88); Image.fromarray(((n * .5 + .5) * 255 + .5).astype('u1')).resize((512, 512), 3).save(ziel + '/MH_Boden_Relief.jpg', quality=86)
    print('Mittel', C2.mean((0, 1)).round(3), 'Streuung', C2.std().round(3))
if __name__ == '__main__': bau(sys.argv[1])

"""Kachelbare Feinstruktur für Ebene 4: Sandboden (Windrippeln mit Gabelungen, Körner, Kiesel, 4 m je Kachel) und Höhlenfels (Klüfte, Schichten, 9 m je Kachel).
Farbe: Faktor auf die gemalte Bodentextur (Mittel 0,526, das Spiel rechnet ×1,9). Dazu je ein Relief als Normalenbild.
  python3 boden.py <Zielordner>"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
N = 1024; rng = np.random.default_rng(4242); Y, X = np.mgrid[0:N, 0:N] / N; TAU = 2 * np.pi
def rausch(o, s, sx=None):
    r = np.zeros((N, N))
    for k in range(o): q = (s / 2 ** k, (sx or s) / 2 ** k); r += nd.gaussian_filter(rng.standard_normal((N, N)), q, mode='wrap') * np.sqrt(q[0] * q[1]) * 0.6 ** k
    return (r - r.mean()) / r.std()
def relief(h, st): dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * st; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * st; n = np.stack([-dx, dy, np.ones_like(dx)], 2); return n / np.linalg.norm(n, axis=2, keepdims=True)
def kiesel(H, C, n, r0, r1, f):
    for _ in range(n):
        x, y = rng.random(2) * N; r = rng.uniform(r0, r1); e = rng.uniform(.6, 1); a = rng.uniform(0, TAU); R = int(r * 1.5) + 2; j, i = np.mgrid[-R:R + 1, -R:R + 1]; u, v = (i * np.cos(a) + j * np.sin(a)) / r, (-i * np.sin(a) + j * np.cos(a)) / (r * e); d = u * u + v * v; q = np.sqrt(np.clip(1 - d, 0, 1)); px, py = (int(x) + i) % N, (int(y) + j) % N; w = d < 1; c = np.array(f) * rng.uniform(.62, 1.12)
        H[py[w], px[w]] = np.maximum(H[py[w], px[w]], H[int(y) % N, int(x) % N] + q[w] * r * .045); C[py[w], px[w]] = c * (.72 + .36 * q[w])[:, None]; s = (d >= 1) & (d < 1.7) & (v > 0); C[py[s], px[s]] *= .84
def norm(C, streu): m = C.mean((0, 1)); C = .526 + (C / m - 1) * .526 * streu; return np.clip(C * (.526 / C.mean((0, 1))), 0, 1)
def speichern(C, n, ziel, name): Image.fromarray(np.clip(C * 255 + .5 + np.random.default_rng(1).uniform(-1.2, 1.2, C.shape), 0, 255).astype('u1')).save(f'{ziel}/{name}.jpg', quality=95, subsampling=0, optimize=True); Image.fromarray(((n * .5 + .5) * 255 + .5).astype('u1')).resize((512, 512), 3).save(f'{ziel}/{name}_Relief.jpg', quality=87); print(name, 'Mittel', C.mean((0, 1)).round(3), 'Streuung', C.std().round(3))

def sand(ziel):
    w = .060 * rausch(3, 90) + .012 * rausch(2, 26); ph = 23 * Y + 2 * X + 6.5 * w + .30 * rausch(2, 34) ; t = ph % 1.0; kamm = np.where(t < .68, np.sin(t / .68 * np.pi / 2) ** 1.4, (1 - (t - .68) / .32) ** 1.1); st = np.clip(.62 + .28 * rausch(3, 70), .12, 1); H = kamm * st + .10 * rausch(3, 40) + .035 * rausch(2, 2.2)
    korn = rausch(1, .9); hell = .80 + .20 * kamm * st + .045 * korn + .05 * rausch(3, 60); lee = np.where((t > .68), 1, 0) * st; hell -= .10 * nd.gaussian_filter(lee.astype(float), 1.2, mode='wrap'); C = np.stack([hell * 1.03, hell * .99, hell * .90], 2); q = korn > 2.3; C[q] *= .70; q = rausch(1, 1.1) > 2.5; C[q] *= 1.22
    kiesel(H, C, 260, 1.6, 4.0, (.86, .74, .62)); kiesel(H, C, 46, 5, 11, (1.0, .88, .74)); speichern(norm(C, .85), relief(nd.gaussian_filter(H, 1.3, mode='wrap'), 5.2), ziel, 'DG_Boden')

def fels(ziel):
    P = rng.random((70, 2)) * N; D = np.full((2, N, N), 1e9); I = np.zeros((N, N), int); wx, wy = X * N + 26 * rausch(3, 40), Y * N + 26 * rausch(3, 40)
    for k, (px, py) in enumerate(P): dx = np.abs(wx - px) % N; dy = np.abs(wy - py) % N; d = np.hypot(np.minimum(dx, N - dx), np.minimum(dy, N - dy) * 1.5); n = d < D[0]; D[1] = np.where(n, D[0], np.minimum(D[1], d)); I = np.where(n, k, I); D[0] = np.where(n, d, D[0])
    kl = np.exp(-((D[1] - D[0]) / 6.0) ** 2); sch = np.sin(TAU * (11 * Y + .9 * rausch(3, 90) * .35)); ton = rng.uniform(-1, 1, 70)[I]; nei = rng.uniform(-1, 1, (70, 2))[I]; H = .5 * ton + (nei[..., 0] * (X * N % 97) + nei[..., 1] * (Y * N % 97)) * .002 + .22 * rausch(4, 40) + .10 * sch - 1.5 * kl + .06 * rausch(2, 3); H = nd.gaussian_filter(H, 1.6, mode='wrap')
    hell = .86 + .06 * ton + .07 * rausch(4, 60) + .035 * sch - .42 * kl + .05 * rausch(2, 2.5) + .10 * np.roll(np.roll(kl, -6, 0), -4, 1); C = np.stack([hell * 1.02, hell * .985, hell * (.94 + .03 * ton)], 2); speichern(norm(C, .95), relief(H, 4.2), ziel, 'DG_Fels')
if __name__ == '__main__': sand(sys.argv[1]); fels(sys.argv[1])

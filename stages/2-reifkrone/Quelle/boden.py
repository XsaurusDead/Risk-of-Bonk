"""Kachelbare Feinstruktur des Schneebodens (3,5 m je Kachel): Windrippeln, Harschkanten, lose Körner, Eiskristalle.
Farbe: Faktor auf die gemalte Bodentextur (Mittel 0,526, das Spiel rechnet ×1,9). Dazu ein Relief als Normalenbild.
  python3 boden.py <Zielordner>"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
N = 2048; rng = np.random.default_rng(4712)

def rausch(o, s, ani=1.0):
    r = np.zeros((N, N))
    for k in range(o): q = nd.gaussian_filter(rng.standard_normal((N, N)), (s / 2 ** k / ani, s / 2 ** k * ani), mode='wrap'); r += q / q.std() * 0.55 ** k
    return r / r.std()

def bau(ziel):
    y, x = np.mgrid[0:N, 0:N] / N * 2 * np.pi; g, w, f, k = rausch(3, 130), rausch(3, 70), rausch(3, 9), rausch(1, 1.6)
    ph = 11 * y + 2 * np.sin(x + 0.6 * np.sin(2 * y)) + 1.1 * w; s = (ph / (2 * np.pi)) % 1.0; rip = np.where(s < 0.72, s / 0.72, (1 - s) / 0.28) ** 1.3   # Rippeln: flach ansteigend, steil abfallend
    st = np.clip(0.55 + 0.45 * g, 0.05, 1); H = 0.42 * rip * st + 0.10 * g + 0.045 * f + 0.012 * k
    kr = rausch(2, 44); harsch = 1 / (1 + np.exp(-(kr - 0.9) * 3.2)); H = H + 0.07 * harsch   # flache Harschbuckel mit weichem Rand
    korn = np.zeros((N, N)); i = rng.integers(0, N, (2, 5200)); korn[i[0], i[1]] = rng.uniform(0.4, 1, 5200); korn = nd.grey_dilation(korn, footprint=np.hypot(*np.mgrid[-3:4, -3:4]) < 3.3, mode='wrap'); korn = nd.gaussian_filter(korn, 1.3, mode='wrap'); H = H + 0.10 * korn
    H = nd.gaussian_filter(H, 1.0, mode='wrap'); tief = np.clip((nd.gaussian_filter(H, 26, mode='wrap') - H) * 1.7, -0.25, 0.55); C = 1 - tief + 0.05 * k * 0.5 + 0.10 * korn; blau = np.clip(tief, 0, 1); C = np.stack([C - 0.16 * blau, C - 0.05 * blau, C + 0.10 * blau], 2); gl = rng.random((N, N)) > 0.9992; gl = nd.gaussian_filter(gl.astype(float), 0.9, mode='wrap') * 6; C += np.clip(gl, 0, 0.5)[..., None]
    klein = lambda A: A.reshape(N // 2, 2, N // 2, 2, -1).mean((1, 3)); C2 = klein(C); C2 = 0.526 + (C2 / C2.mean((0, 1)) - 1) * 0.526 * 0.72; C2 = np.clip(C2 * (0.526 / C2.mean((0, 1))), 0, 1); h = klein(H)[..., 0]; q = 8.0; dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * q; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * q; n = np.stack([-dx, dy, np.ones_like(dx)], 2); n /= np.linalg.norm(n, axis=2, keepdims=True)
    Image.fromarray(np.clip(C2 * 255 + .5 + np.random.default_rng(1).uniform(-1.2, 1.2, C2.shape), 0, 255).astype('u1')).save(ziel + '/RK_Boden.jpg', quality=95, subsampling=0, optimize=True); Image.fromarray(((n * .5 + .5) * 255 + .5).astype('u1')).resize((512, 512), 3).save(ziel + '/RK_Boden_Relief.jpg', quality=86); print('Mittel', C2.mean((0, 1)).round(3), 'Streuung', C2.std().round(3))
if __name__ == '__main__': bau(sys.argv[1])

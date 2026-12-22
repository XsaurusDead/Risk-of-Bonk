"""Eistextur für zugefrorene Seen, kachelbar.   python3 eis.py  →  Texturen/WA_Eis.jpg  1024²: R = Risse, G = eingefrorene Luftblasen, B = Reif und Schnee"""
import os, numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from wellen import rausch, ZIEL
n = 1024


def kanten(zahl, r, warp, breite, gx, gy):
    """Bruchkanten: Grenzen zwischen zufälligen Schollen, leicht verbogen; jede Kante hat ihre eigene Stärke."""
    P = r.uniform(0, n, (zahl, 2)); Q = np.concatenate([P + [a, b] for a in (-n, 0, n) for b in (-n, 0, n)]); nr = np.tile(np.arange(zahl), 9)
    d, i = cKDTree(Q).query(np.stack([gx + warp[0], gy + warp[1]], -1).reshape(-1, 2), k=2, workers=1); A, B = Q[i[:, 0]], Q[i[:, 1]]
    ab = (d[:, 1] ** 2 - d[:, 0] ** 2) / (2 * np.maximum(np.hypot(*(A - B).T), 1)); a, b = nr[i[:, 0]], nr[i[:, 1]]; lo, hi = np.minimum(a, b), np.maximum(a, b)
    st = np.modf(np.sin(lo * 12.9898 + hi * 78.233) * 43758.5453)[0] % 1.0; return ab.reshape(n, n), st.reshape(n, n), breite * (0.5 + st.reshape(n, n))


def eis():
    r = np.random.default_rng(21); gy, gx = np.mgrid[0:n, 0:n].astype(np.float64); w = lambda f, k: (rausch(n, f, r) * k, rausch(n, f, r) * k)
    a, b, c = rausch(n, 2.5, r), rausch(n, 9, r), rausch(n, 60, r); w1 = w(3, 26); w1b = w(26, 2.2); R = np.zeros((n, n))
    for zahl, warp, br, ab_, k in ((13, (w1[0] + w1b[0], w1[1] + w1b[1]), 1.7, .15, 1.0), (60, (w1[0] * .8 + w1b[0] * 1.3, w1[1] * .8 + w1b[1] * 1.3), 1.0, .50, .62), (330, (w1b[0] * 1.5, w1b[1] * 1.5), .7, .80, .34)):
        d, st, bb = kanten(zahl, r, warp, br, gx, gy); an = np.clip((st - ab_) * 5, 0, 1) * np.clip(1.1 + .55 * a if zahl > 20 else 1, 0, 1); an *= np.clip(.75 + .35 * b, .25, 1)
        R = np.maximum(R, k * an * (np.exp(-(d / bb) ** 2) + .28 * np.exp(-d / (bb * 5)) * np.clip(.6 + .4 * c, 0, 1.4)))
    # Blasen: in Trauben, flach gedrückt, mit hellem Rand
    G = np.zeros((n, n)); nest = [(r.uniform(0, n), r.uniform(0, n), r.uniform(50, 130)) for _ in range(9)]; L = []
    for x, y, s in nest:
        for _ in range(int(r.integers(26, 60))): L.append((x + r.normal() * s, y + r.normal() * s, 1.8 + 11 * r.uniform() ** 3.2))
    for _ in range(170): L.append((r.uniform(0, n), r.uniform(0, n), 1.2 + 3.2 * r.uniform() ** 2))
    for x, y, q in L:
        g = int(q * 1.5) + 3; ix, iy = np.arange(int(x) - g, int(x) + g + 1), np.arange(int(y) - g, int(y) + g + 1); dx, dy = np.meshgrid(ix - x, iy - y); wi = np.arctan2(dy, dx); d = np.hypot(dx, dy) / (q * (1 + .10 * np.sin(wi * 2 + x) + .06 * np.sin(wi * 3 + y)))
        v = np.clip((1 - d) * q / 1.3, 0, 1) * (.42 + .58 * np.clip(d, 0, 1) ** 3 + .35 * np.exp(-((dx + q * .35) ** 2 + (dy + q * .35) ** 2) / (q * .25 + .4) ** 2)); I = np.ix_(iy % n, ix % n); G[I] = np.maximum(G[I], v)
    # Reif: weiche Wehen, darüber feine Kratzer und Körnung
    s1, s2 = rausch(n, 4, r), rausch(n, 16, r); kr = np.fft.fft2(r.normal(size=(n, n))); k = np.fft.fftfreq(n, 1 / n); kx, ky = np.meshgrid(k, k); kratz = np.zeros((n, n))
    for wi in (.35, 1.25, 2.4): u, v = kx * np.cos(wi) + ky * np.sin(wi), -kx * np.sin(wi) + ky * np.cos(wi); f = np.fft.ifft2(kr * np.exp(-(u / 5) ** 2 - ((np.abs(v) - 150) / 90) ** 2)).real; f /= f.std(); kratz = np.maximum(kratz, np.clip(f - 1.9, 0, 1.5) / 1.5)
    B = np.clip(.40 + .17 * s1 + .09 * s2 + .05 * c + .22 * kratz, 0, 1)
    A = np.stack([np.clip(R, 0, 1), np.clip(G, 0, 1), B], -1); Image.fromarray((A * 255 + .5).astype(np.uint8)).save(f'{ZIEL}/WA_Eis.jpg', quality=88, subsampling=0); print('Eis', A.mean((0, 1)).round(3), os.path.getsize(f'{ZIEL}/WA_Eis.jpg') // 1024, 'KB')


if __name__ == '__main__': eis()

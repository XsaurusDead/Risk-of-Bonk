"""Wassertexturen: eine kachelbare, in sich geschlossene Wellenbewegung (Meeresspektrum per FFT) mit echten Lichtnetzen (Kaustik) am Grund.
  python3 wellen.py    →  Texturen/WA_Wellen.jpg   8 × 4 Bilder zu 256²: R, G = Neigung der Oberfläche in x und z, B = Lichtnetz
                          Texturen/WA_Grund.jpg    1024²: Kiesel, Sand und Algen, kachelbar (Farbe)"""
import os, sys, numpy as np
from PIL import Image
HIER = os.path.dirname(os.path.abspath(__file__)); ZIEL = os.path.join(HIER, '..', 'Texturen')
N, F, L, DAUER = 256, 32, 3.2, 6.4   # Pixel, Bilder, Kachel in Metern, Sekunden je Umlauf


def spektrum(seed=5):
    r = np.random.default_rng(seed); k = np.fft.fftfreq(N, 1 / N) * 2 * np.pi / L; kx, kz = np.meshgrid(k, k); K = np.hypot(kx, kz); K[0, 0] = 1
    w = np.array([np.cos(.6), np.sin(.6)]); ri = (kx * w[0] + kz * w[1]) / K; wind = .30 + .70 * ri ** 2
    E = np.exp(-1.0 / (K * .34) ** 2) / K ** 3.9 * wind * np.exp(-(K / 46) ** 2); A = np.sqrt(E) * (r.normal(size=(N, N)) + 1j * r.normal(size=(N, N))); A[0, 0] = 0
    om = np.sqrt(9.81 * K + 7.3e-5 * K ** 3) * .62; om = np.round(om * DAUER / (2 * np.pi)); om = np.maximum(om, 1) * 2 * np.pi / DAUER   # auf ganze Umläufe gerundet: die Schleife schließt
    return kx, kz, K, A, om


def bild(t, S):
    kx, kz, K, A, om = S; f = np.exp(1j * om * t); neg = np.roll(np.roll(A[::-1, ::-1], 1, 0), 1, 1).conj(); H = A * f + neg * f.conj()
    h = np.fft.ifft2(H).real; sx = np.fft.ifft2(1j * kx * H).real; sz = np.fft.ifft2(1j * kz * H).real; return h, sx, sz


def netz(sx, sz, tiefe):
    """Lichtstrahlen brechen an der Oberfläche und sammeln sich am Grund: Dichte der auftreffenden Strahlen."""
    M = 5; g = (np.arange(N * M) + .5) / M; X, Z = np.meshgrid(g, g); i = X.astype(int) % N; j = Z.astype(int) % N; fx, fz = X % 1, Z % 1
    def b(a): i1, j1 = (i + 1) % N, (j + 1) % N; return (a[j, i] * (1 - fx) + a[j, i1] * fx) * (1 - fz) + (a[j1, i] * (1 - fx) + a[j1, i1] * fx) * fz
    k = .25 * tiefe * N / L; px = X - b(sx) * k; pz = Z - b(sz) * k; D = np.zeros((N, N)); ix, iz = np.floor(px).astype(int), np.floor(pz).astype(int); wx, wz = px - ix, pz - iz
    for a, c, w in ((0, 0, (1 - wx) * (1 - wz)), (1, 0, wx * (1 - wz)), (0, 1, (1 - wx) * wz), (1, 1, wx * wz)): np.add.at(D, ((iz + c) % N, (ix + a) % N), w)
    return D / (M * M)


def wellen():
    S = spektrum(); B = [bild(i / F * DAUER, S) for i in range(F)]; s = np.sqrt(np.mean([b[1] ** 2 + b[2] ** 2 for b in B])); ziel = .17   # mittlere Steigung
    out = Image.new('RGB', (N * 8, N * 4)); st = []
    for i, (h, sx, sz) in enumerate(B):
        sx, sz = sx / s * ziel, sz / s * ziel; C = netz(sx, sz, 1.5); C = np.clip((C - .55) / 3.4, 0, 1) ** .8; st.append((np.abs(sx).max(), C.mean(), C.max()))
        out.paste(Image.fromarray((np.stack([np.clip(.5 + sx, 0, 1), np.clip(.5 + sz, 0, 1), C], -1) * 255 + .5).astype(np.uint8)), (i % 8 * N, i // 8 * N))
    out.save(f'{ZIEL}/WA_Wellen.jpg', quality=88, subsampling=0); print('Wellen', st[0], st[9], os.path.getsize(f'{ZIEL}/WA_Wellen.jpg') // 1024, 'KB')


def rausch(n, f, r):
    k = np.fft.fftfreq(n, 1 / n); K = np.hypot(*np.meshgrid(k, k)); K[0, 0] = 1; Z = np.fft.fft2(r.normal(size=(n, n))) * np.exp(-((K - f) / (f * .55)) ** 2); a = np.fft.ifft2(Z).real; return a / a.std()


def grund(n=1024):
    r = np.random.default_rng(11); Y, X = np.mgrid[0:n, 0:n].astype(np.float32); farbe = np.zeros((n, n, 3), np.float32); hoch = np.zeros((n, n), np.float32)
    a, b, c = rausch(n, 3, r), rausch(n, 14, r), rausch(n, 110, r); sand = np.array([.60, .52, .38]) * (1 + .07 * a + .05 * b + .06 * c)[..., None]; farbe[:] = sand; hoch[:] = .10 * a + .03 * c
    T = np.array([[.44, .42, .40], [.56, .50, .43], [.36, .37, .38], [.62, .58, .52], [.42, .34, .28], [.50, .47, .50], [.30, .33, .30]]); reihe = []
    for rr, m in ((58, 26), (40, 90), (27, 240), (17, 620), (10, 1300)):
        for _ in range(m): reihe.append((rr * r.uniform(.75, 1.3), r.uniform(0, n), r.uniform(0, n)))
    dichte = rausch(n, 2.2, np.random.default_rng(3)); reihe = [q for q in reihe if dichte[int(q[2]) % n, int(q[1]) % n] > r.uniform(-1.6, .9) or q[0] > 34]
    for rad, cx, cz in sorted(reihe, key=lambda q: q[0]):
        g = int(rad * 1.9) + 3; ix = np.arange(int(cx) - g, int(cx) + g + 1); iz = np.arange(int(cz) - g, int(cz) + g + 1); dx, dz = np.meshgrid(ix - cx, iz - cz); w = r.uniform(0, 6.28); e = r.uniform(.62, .92); u = (dx * np.cos(w) + dz * np.sin(w)); v = (-dx * np.sin(w) + dz * np.cos(w)) / e
        wi = np.arctan2(v, u); q = np.hypot(u, v) / rad / (1 + .08 * np.sin(wi * 2 + r.uniform(0, 6)) + .05 * np.sin(wi * 3 + r.uniform(0, 6)) + .03 * np.sin(wi * 5 + r.uniform(0, 6))); I = np.ix_(iz % n, ix % n)
        sch = np.hypot(dx - rad * .16, dz - rad * .20) / rad; s = np.clip(1.35 - sch, 0, 1) * .5 * (q > 1); farbe[I] *= (1 - s * .75)[..., None]   # Schatten auf dem Sand
        k = np.clip((1 - q) * rad / 1.6, 0, 1); hh = np.sqrt(np.clip(1 - q ** 2, 0, 1)); li = .66 + .50 * hh - .22 * (u * np.cos(w + .9) + v * np.sin(w + .9)) / rad * (1 - hh * .4); t = T[r.integers(len(T))] * r.uniform(.8, 1.15)
        ader = 1 + .10 * np.sin(v / rad * r.uniform(4, 9) + 1.0 * a[I] + r.uniform(0, 6)) + .025 * c[I]; f = t[None, None] * (li * ader)[..., None]; farbe[I] = farbe[I] * (1 - k[..., None]) + f * k[..., None]
    alg = np.clip(rausch(n, 5, np.random.default_rng(8)) - .75, 0, 1) * np.clip(.5 + .5 * b, 0, 1); farbe = farbe * (1 - .55 * alg[..., None]) + np.array([.20, .30, .14]) * .55 * alg[..., None]
    Image.fromarray((np.clip(farbe, 0, 1) * 255).astype(np.uint8)).save(f'{ZIEL}/WA_Grund.jpg', quality=88); print('Grund', farbe.mean((0, 1)), os.path.getsize(f'{ZIEL}/WA_Grund.jpg') // 1024, 'KB')


if __name__ == '__main__':
    os.makedirs(ZIEL, exist_ok=True); wellen(); grund()

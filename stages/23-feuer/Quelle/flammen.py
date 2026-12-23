"""Echtes Feuer: rechnet drei Flammen als räumliche Strömung (Auftrieb, Wirbel, Abkühlung) und legt je 64 Bilder als Schleife ab.
  python3 flammen.py <fackel|lager|vorhang> <ziel.npy> [klein]
Jedes Bild: Leuchtkraft entlang der Blickrichtung aufsummiert, 128 breit x 256 hoch, 0 … 1. blatt.py setzt daraus das Bilderblatt fürs Spiel zusammen."""
import os, sys, time, numpy as np, numba as nb, scipy.fft as F
from numba import njit, prange
nb.set_num_threads(1)
ART, ZIEL = sys.argv[1], sys.argv[2]; KLEIN = len(sys.argv) > 3
# Zellen: x quer, y Tiefe, z hoch. Höhe der Kiste = 2
NX, NY, NZ = dict(fackel=(80, 64, 160), lager=(96, 80, 176), vorhang=(128, 40, 160))[ART]
if KLEIN: NX, NY, NZ = NX // 2, NY // 2, NZ // 2
h = 2.0 / NZ; DT = 1 / 60; BILDER, JE, VOR, BLENDE = 64, 2, 150, 14
rng = np.random.default_rng(dict(fackel=3, lager=11, vorhang=23)[ART])

@njit(fastmath=True, parallel=False)
def trage(f, u, v, w, k, out):
    """f mit der Strömung tragen (rückwärts, linear). x und y laufen im Ring, z ist unten und oben fest."""
    X, Y, Z = f.shape
    for i in range(X):
        for j in range(Y):
            for l in range(Z):
                x = i - k * u[i, j, l]; y = j - k * v[i, j, l]; z = l - k * w[i, j, l]
                z = 0.0 if z < 0 else (Z - 1.001 if z > Z - 1.001 else z)
                a = int(np.floor(x)); b = int(np.floor(y)); c = int(z); fx, fy, fz = x - a, y - b, z - c
                a0, a1, b0, b1 = a % X, (a + 1) % X, b % Y, (b + 1) % Y
                out[i, j, l] = ((f[a0, b0, c] * (1 - fx) + f[a1, b0, c] * fx) * (1 - fy) + (f[a0, b1, c] * (1 - fx) + f[a1, b1, c] * fx) * fy) * (1 - fz) + \
                    ((f[a0, b0, c + 1] * (1 - fx) + f[a1, b0, c + 1] * fx) * (1 - fy) + (f[a0, b1, c + 1] * (1 - fx) + f[a1, b1, c + 1] * fx) * fy) * fz
    return out

@njit(fastmath=True)
def rahmen(f, u, v, w, k, q):
    """Werte auf den Bereich der acht Ausgangszellen begrenzen: scharf, aber ohne Streifen"""
    X, Y, Z = f.shape
    for i in range(X):
        for j in range(Y):
            for l in range(Z):
                x = i - k * u[i, j, l]; y = j - k * v[i, j, l]; z = l - k * w[i, j, l]; z = 0.0 if z < 0 else (Z - 1.001 if z > Z - 1.001 else z)
                a = int(np.floor(x)); b = int(np.floor(y)); c = int(z); lo = 9.0; hi = -9.0
                for m in range(8):
                    g = f[(a + (m & 1)) % X, (b + ((m >> 1) & 1)) % Y, c + (m >> 2)]; lo = min(lo, g); hi = max(hi, g)
                q[i, j, l] = min(max(q[i, j, l], lo), hi)
    return q

def scharf(f, u, v, w, k):
    """MacCormack: vor und zurück tragen und den Fehler abziehen, damit die Zungen scharf bleiben"""
    a = trage(f, u, v, w, k, np.empty_like(f)); b = trage(a, u, v, w, -k, np.empty_like(f)); return rahmen(f, u, v, w, k, a + .5 * (f - b))

kx = np.arange(NX // 2 + 1); ky = np.arange(NY); kz = np.arange(NZ)
LAP = (2 * np.cos(2 * np.pi * kx / NX) - 2)[:, None, None] + (2 * np.cos(2 * np.pi * ky / NY) - 2)[None, :, None] + (2 * np.cos(np.pi * kz / NZ) - 2)[None, None, :]
LAP[0, 0, 0] = 1
def druck(u, v, w, quell):
    """Strömung quellfrei machen: x, y im Ring, z mit festem Boden (Kosinus)"""
    d = np.roll(u, -1, 0) - u + np.roll(v, -1, 1) - v; d[:, :, :-1] += w[:, :, 1:] - w[:, :, :-1]
    d -= quell   # die Glut dehnt sich aus
    q = F.dct(F.fft(F.rfft(d, axis=0), axis=1), type=2, axis=2); q /= LAP; q[0, 0, 0] = 0
    p = F.irfft(F.ifft(F.idct(q, type=2, axis=2), axis=1), n=NX, axis=0).astype(np.float32)
    u -= p - np.roll(p, 1, 0); v -= p - np.roll(p, 1, 1); w[:, :, 1:] -= p[:, :, 1:] - p[:, :, :-1]; w[:, :, 0] = 0

@njit(fastmath=True)
def wirbel(u, v, w, e):
    """Kleine Wirbel erhalten, die das grobe Gitter sonst verschluckt"""
    X, Y, Z = u.shape; ox = np.zeros_like(u); oy = np.zeros_like(u); oz = np.zeros_like(u); m = np.zeros_like(u)
    for i in range(X):
        for j in range(Y):
            for l in range(1, Z - 1):
                a, b, c, d = (i + 1) % X, i - 1, (j + 1) % Y, j - 1
                ox[i, j, l] = .5 * (w[i, c, l] - w[i, d, l] - v[i, j, l + 1] + v[i, j, l - 1]); oy[i, j, l] = .5 * (u[i, j, l + 1] - u[i, j, l - 1] - w[a, j, l] + w[b, j, l]); oz[i, j, l] = .5 * (v[a, j, l] - v[b, j, l] - u[i, c, l] + u[i, d, l])
                m[i, j, l] = np.sqrt(ox[i, j, l] ** 2 + oy[i, j, l] ** 2 + oz[i, j, l] ** 2)
    for i in range(X):
        for j in range(Y):
            for l in range(1, Z - 1):
                a, b, c, d = (i + 1) % X, i - 1, (j + 1) % Y, j - 1; nx = m[a, j, l] - m[b, j, l]; ny = m[i, c, l] - m[i, d, l]; nz = m[i, j, l + 1] - m[i, j, l - 1]; q = e / (np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-5)
                u[i, j, l] += q * (ny * oz[i, j, l] - nz * oy[i, j, l]); v[i, j, l] += q * (nz * ox[i, j, l] - nx * oz[i, j, l]); w[i, j, l] += q * (nx * oy[i, j, l] - ny * ox[i, j, l])

X, Y, Z = np.meshgrid((np.arange(NX) + .5) * h - NX * h / 2, (np.arange(NY) + .5) * h - NY * h / 2, (np.arange(NZ) + .5) * h, indexing='ij'); X, Y, Z = (q.astype(np.float32) for q in (X, Y, Z))
u, v, w, T = (np.zeros((NX, NY, NZ), np.float32) for _ in range(4))
# Quelle: Glut am Boden, deren Stärke fleckig wandert
P = rng.uniform(0, 6.28, (9, 3)); Q = rng.uniform(4, 13, (9, 2)) * rng.choice([-1, 1], (9, 2)); SP = rng.uniform(1.5, 6, 9)
if ART == 'vorhang': Q[:, 0] = np.round(Q[:, 0] * NX * h / 6.283) * 6.283 / (NX * h)
def fleck(t): return sum(np.sin(X[:, :, :1] * Q[i, 0] + Y[:, :, :1] * Q[i, 1] + P[i, 0] + t * SP[i]) for i in range(9)) / 9 * 1.7
def quelle(t):
    n = fleck(t)
    if ART == 'fackel': r = np.hypot(X, Y); g = np.clip((.27 - r) / .16, 0, 1) * np.clip(1.25 - Z / (.17 * np.sqrt(np.clip(1 - (r / .28) ** 2, 1e-4, 1))), 0, 1)
    elif ART == 'lager':
        g = np.clip((.36 - np.hypot(X, Y * 1.15)) / .08, 0, 1)
        for i in range(5): a = i * 1.257 + .4; g = np.maximum(g * .8, 1.15 * np.clip((.115 - np.hypot(X - .20 * np.cos(a), Y - .20 * np.sin(a))) / .04, 0, 1))
        g = g * np.clip(1.25 - Z / (.15 * np.sqrt(np.clip(1 - (np.hypot(X, Y * 1.15) / .38) ** 2, 1e-4, 1))), 0, 1)
    else: g = np.clip((.085 - np.abs(Y)) / .03, 0, 1) * (Z < .08)
    return np.clip(g * (.95 + .55 * n), 0, 1.35).astype(np.float32)
KUEHL, AUF, WIRB = [float(q) for q in os.environ['KAW'].split(',')] if 'KAW' in os.environ else dict(fackel=(2.2, 14., .40), lager=(2.0, 13.5, .32), vorhang=(1.7, 13., .34))[ART]
ZUG = dict(fackel=float(os.environ.get("ZUG", 7)), lager=9., vorhang=0.)[ART]
STEIG = float(os.environ.get('STEIG', dict(fackel=.25, lager=.08, vorhang=0.)[ART]))
SPITZ = 0 if ART == 'vorhang' else 7. * np.clip(np.hypot(X, Y) / (dict(fackel=.30, lager=.44)[ART] * np.clip(1.12 - Z / 1.55, .06, 1)) - .55, 0, 1.2)   # außen und oben kühlt es schneller: die Flamme läuft spitz zu
daempf = np.clip((Z - 1.72) / .28, 0, 1) * .25
def schritt(t):
    global u, v, w, T
    k = DT / h; m = w + STEIG * np.minimum(1, Z * 6)   # Grundströmung nach oben: zieht die Spitzen zu Zungen aus, statt dass sie sich zu Pilzen rollen
    a, b, c = (trage(q, u, v, m, k, np.empty_like(q)) for q in (u, v, w)); T = scharf(T, u, v, m, k); u, v, w = a, b, c
    q = quelle(t); T = np.maximum(T, q); w += DT * AUF * T
    T -= DT * (KUEHL * (.35 + T * T * .9) + SPITZ + 2.2 * np.clip(Z - 1.45, 0, 1)); np.maximum(T, 0, out=T)
    wirbel(u, v, w, WIRB * DT / .0166 * .35)
    if ART != 'vorhang':   # Luft wird zur Mitte gezogen, seitlich hinaus gibt es nichts
        rand = np.clip((np.abs(X) / (NX * h / 2) - .8) / .2, 0, 1) ** 2; u *= 1 - rand * .5; T *= 1 - rand * .3
    for q in (u, v, w): q *= 1 - daempf
    if ART != 'vorhang': u -= DT * ZUG * X * np.minimum(1, Z * 2); v -= DT * ZUG * Y * np.minimum(1, Z * 2); u -= u.mean((0, 1), keepdims=True)   # Luft strömt zur Mitte, kein Wind quer durch die Kiste
    v -= v.mean((0, 1), keepdims=True)
    u += (np.sin(t * 2.3) + .6 * np.sin(t * 5.1 + 1)) * .006 * Z
    druck(u, v, w, 2.0 * h * q)
def bild():
    """Leuchten entlang der Tiefe: heiße Stellen hell, dichte Flamme verdeckt sich selbst ein wenig"""
    e = np.clip((T - .10) / .9, 0, 1.3) ** 1.35; tief = np.zeros((NX, NZ), np.float32); durch = np.ones((NX, NZ), np.float32)
    for j in range(NY): s = e[:, j]; tief += durch * s; durch *= np.exp(-s * .16)
    return tief
t0 = time.time(); t = 0.; B = []
for n in range(VOR + (BILDER + BLENDE) * JE):
    schritt(t); t += DT
    if n >= VOR and (n - VOR) % JE == JE - 1: B.append(bild())
    if n in (5, VOR): print(ART, n, round(time.time() - t0, 1), 's  T max', round(float(T.max()), 2), 'w max', round(float(w.max()), 2), flush=True)
B = np.array(B); W = np.linspace(0, 1, BLENDE + 2)[1:-1, None, None]; B[:BLENDE] = B[:BLENDE] * W + B[BILDER:] * (1 - W); B = B[:BILDER]   # Schleife schließen
np.save(ZIEL, B); print(ART, 'fertig', round(time.time() - t0, 1), 's', B.shape, 'max', round(float(B.max()), 2), 'Perzentil', np.round(np.percentile(B[B > .02], [50, 90, 99]), 2))

"""Miniaturen der echten Bausteine für die Holo-Karte.
Eingang: Punktwolken aus dem Spiel (minidaten.cjs: Lage, Normale, Farbe, Leuchten je Punkt). Daraus wird eine geschlossene Hülle gerechnet
(Abstandsfeld, Hohlräume gefüllt, Marching Cubes), geglättet, auf Zielgröße vereinfacht, eingefärbt und mit Umgebungsschatten versehen.
So bleibt auch aus hundert Einzelteilen oder zehntausend Blättern ein sauberer kleiner Körper."""
import sys, os, json, re, urllib.parse
sys.path[:0] = ['/home/user/Risk-of-Bonk/mondschloss/Quelle', '/home/user/Risk-of-Bonk/stages/werkstatt']
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes
import fast_simplification as fs
from strahlen import ao
AUS = re.compile(r'_(fern|mittel)$|^Grass|^RW_(Grass|Sedge|Fescue|Path|Flax|Star|Poppy|Pebble)|^RockPath|^Pebble|^Floor|^Clover|^Plant_|^Flower|^Mushroom|^Fern|^Candles|^BearTrap|^ChainCoil|^RF_(Schneegras|Trittsteine|Bodenplatte|Runenkreis|Rosette|Schneewehe|Schneehaufen|Kette)|^NZ_Gipfel|Verzug|^Haengeseil|^Deckenhaken|Zapfen|Tropfstein|Stalaktit|Lichtschacht|Sandwirbel|Treibsand|Deckenzapfen|Wurzelhang|Hoehlenwand|Hallenwand|^GT_Decke\d')
LAUB = re.compile(r'Tree|Pine|Birch|RW_(Oak|Cherry|Birch|Pine|Bloom|Hedge|Moss|Briar|Wheat|Reed|Fern)|Bush|TallThick|Tanne|birke|Ranken|Palme|Schilf|Rohrkolben|Glutbaum|busch')
VOX = 0.105   # Meter je Rasterschritt: feiner sieht das Auge auf der Karte nicht (1 : 280)


def huelle(P, laub, res):
    """Erst eine dicke Hülle (schließt Fugen, Fenster und Lücken zwischen Blättern), dann von ihrer Außenhaut wieder nach innen auf die wahre Oberfläche."""
    lo, hi = P.min(0), P.max(0); h = (hi - lo).max() / res; R = (3.0 if laub else 2.3) * h; t = (0.85 if laub else 0.55) * h; o = lo - 6 * h; n = np.ceil((hi - o) / h).astype(int) + 7
    I = np.floor((P - o) / h).astype(int); occ = np.zeros(n, bool); occ[tuple(I.T)] = True; band = nd.binary_dilation(occ, np.ones((3, 3, 3), bool), 4)
    Q = np.argwhere(band); d = np.full(n, 6 * h); T = cKDTree(P); d[tuple(Q.T)] = T.query(Q * h + o, k=1, workers=1)[0]; d -= R
    lab, _ = nd.label(d > 0); aussen = lab == lab[0, 0, 0]; d = np.where(aussen, d, -np.maximum(np.abs(d), 0.35 * h)); H, _, _, _ = marching_cubes(d, 0.0); H = H * h + o
    B = np.argwhere(d < 0); e = np.full(n, R - t + 0.0); q = cKDTree(H).query(B * h + o, k=1, workers=1)[0]; e[tuple(B.T)] = (R - t) - q; g = np.where(d < 0, e, R - t + np.minimum(d, 3 * h))
    g = nd.gaussian_filter(g, 0.8 if laub else 0.5); V, F, _, _ = marching_cubes(g, 0.0); V = V * h + o; F = F[:, ::-1].astype(np.int64)
    vol = np.einsum('ij,ij->i', V[F[:, 0]], np.cross(V[F[:, 1]], V[F[:, 2]])).sum(); F = F if vol > 0 else F[:, ::-1]; V = glatt(V, F, 2 if laub else 1); N = nk(V, F); return V - N * t * (0.2 if laub else 0.4), F, h


def nk(V, F):
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N = np.zeros_like(V)
    for k in range(3): np.add.at(N, F[:, k], fn)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-20)


def glatt(V, F, n):
    E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); g = np.bincount(E.ravel(), minlength=len(V))[:, None]
    for i in range(n * 2):
        S = np.zeros_like(V); np.add.at(S, E[:, 0], V[E[:, 1]]); np.add.at(S, E[:, 1], V[E[:, 0]]); V = V + (0.5 if i % 2 == 0 else -0.52) * (S / np.maximum(g, 1) - V)
    return V


def kuerzer(V, F, ziel):
    if len(F) <= ziel: return V, F
    m = V.mean(0); s = 1 / np.ptp(V, axis=0).max(); W, G = (V - m) * s, F
    for a in (3, 4, 6, 8, 10):   # sanft beginnen, erst wenn es nicht reicht gröber
        W, G = fs.simplify(np.asarray(W, np.float32), np.asarray(G, np.int32), target_count=int(ziel), agg=a)
        if len(G) <= ziel * 1.08: break
    return np.asarray(W, float) / s + m, np.asarray(G, int)


def farben(V, N, P, PN, C, h, T, laub):
    k = 24 if laub else 10; d, i = T.query(V, k=k); w = np.exp(-(d / (d[:, :1] + 0.8 * h)) ** 2) * (0.15 + np.clip((PN[i] * N[:, None]).sum(-1), 0, 1) ** 1.5); w /= w.sum(1, keepdims=True); return (C[i] * w[..., None]).sum(1)


def kanten(V, F, N0, wink=0.55):
    """Harte Kanten: Ecken teilen, wo die Fläche stark von der weichen Normale abweicht (Dächer, Mauern)."""
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); fl = np.linalg.norm(fn, axis=1, keepdims=True); fn = fn / np.maximum(fl, 1e-20); c = F.ravel(); f = np.repeat(np.arange(len(F)), 3); ords = np.argsort(c, kind='stable'); start = np.searchsorted(c[ords], np.arange(len(V) + 1))
    eck = np.empty((len(c), 3))
    for v in range(len(V)):
        e = ords[start[v]:start[v + 1]]
        if not len(e): continue
        A = fn[f[e]]; G = (A @ A.T) > wink; S = (G * fl[f[e]].T) @ A; eck[e] = S / np.maximum(np.linalg.norm(S, axis=1, keepdims=True), 1e-20)
    key = np.concatenate([c[:, None], np.round(eck * 5).astype(int)], 1); _, erst, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); return V[c[erst]], eck[erst], inv.reshape(-1, 3)


def saettig(C, s=1.22, k=1.10):
    g = (C * [0.2126, 0.7152, 0.0722]).sum(1, keepdims=True); C = g + (C - g) * s; q = np.sqrt(np.clip(C, 0, 1)); q = np.clip((q - 0.42) * k + 0.45, 0, 1); return q * q


def einer(name, daten, z, stufen=None):
    b = np.fromfile(f'{daten}/{urllib.parse.quote(name, safe="")}.bin', np.uint8); n = len(b) // 20; P = b[:n * 12].view(np.float32).reshape(-1, 3).astype(float); Q = b[n * 12:].reshape(-1, 8); C = (Q[:, :3] / 255.0) ** 2; G = Q[:, 3] / 255.0; PN = Q[:, 4:7].view(np.int8) / 127.0
    ok = np.isfinite(P).all(1); P, C, G, PN = P[ok], C[ok], G[ok], PN[ok]; laub = bool(LAUB.search(name)); gr = np.ptp(P, axis=0); echt = gr.max() * z['smax']
    res = int(np.clip(echt / VOX, 46, 120)); V, F, h = huelle(P, laub, res); T = cKDTree(P); aus = {}; stufen = stufen or zahlen(0.5 * np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1).sum() * z['smax'] ** 2, laub)
    unten = V[:, 1].min()
    for st, ziel in stufen.items():
        W, H = kuerzer(V, F, ziel); N = nk(W, H); fy = np.cross(W[H[:, 1]] - W[H[:, 0]], W[H[:, 2]] - W[H[:, 0]]); fy = fy[:, 1] / np.maximum(np.linalg.norm(fy, axis=1), 1e-20); H = H[~((fy < -0.75) & (W[H][:, :, 1].max(1) < unten + 2.2 * h))]   # Sohle sieht niemand
        if laub: u, inv = np.unique(H, return_inverse=True); W2, N2, H2 = W[u], N[u], inv.reshape(-1, 3)
        else: W2, N2, H2 = kanten(W, H, N)
        if laub: m = (P.max(0) + P.min(0)) / 2; r = (W2 - m); r[:, 1] = r[:, 1] * 0.6 + gr[1] * 0.12; r /= np.maximum(np.linalg.norm(r, axis=1, keepdims=True), 1e-9); N2 = N2 * 0.62 + r * 0.38; N2 /= np.linalg.norm(N2, axis=1, keepdims=True)
        c = np.concatenate([C, G[:, None]], 1); c = farben(W2, N2, P, PN, c, h, T, laub); bo = np.array([[-1, 0, -1], [1, 0, -1], [1, 0, 1], [-1, 0, 1]], float) * gr.max() * 1.5; bo[:, 1] = unten + 0.02 * gr[1]
        a = ao(np.concatenate([W2, bo]), np.concatenate([N2, np.tile([0, 1.0, 0], (4, 1))]), np.concatenate([H2, np.array([[0, 2, 1], [0, 3, 2]]) + len(W2)]), gr.max() * 0.35, n=40, eps=h * 0.4)[:len(W2)]
        gl = np.clip((c[:, 3] - 0.35) * 2.2, 0, 1); c3 = saettig(c[:, :3]) * (0.30 + 0.70 * a * (1 - gl) + 0.70 * gl)[:, None]; aus[st] = dict(P=W2, N=N2, C=c3, G=gl, F=H2)
    return aus
def zahlen(flaeche, laub):
    """Dreiecke nach der Fläche des Bausteins auf der Karte (in Rasterpunkten der Brille: 12 cm in der Welt)."""
    f = flaeche / 0.0144; pc = float(np.clip(f / (17 if laub else 9), 170, 14000)); q = float(np.clip(f / (125 if laub else 60), 64 if laub else 76, 2200)); return dict(voll=int(min(26000, pc * 5)), pc=int(pc), q=int(q))

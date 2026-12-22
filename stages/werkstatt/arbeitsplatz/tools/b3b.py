"""b3b.py bild.png spalten b h 'Name[:art][@dir=x,y,z;zoom=1;t=0;ziel=x,y,z]' … – Stage 3 Paket B: baut mit bauen.eins, schreibt GLBs wie bauen.py und zeichnet ohne Browser (embree). Aufruf nur über schwer.sh probe."""
import sys, os, json, time
S_ = '/tmp/claude-0/s/770833075347/scratchpad'; ST = '/home/user/Risk-of-Bonk/stages/3-erzherz'; arg = sys.argv[1:]; sys.argv = ['bauen.py', ST]; sys.path.insert(0, '/home/user/Risk-of-Bonk/stages/werkstatt'); sys.dont_write_bytecode = True
_g = __import__('glob'); _o = _g.glob; _g.glob = lambda p, **k: [f for f in _o(p, **k) if 'm_*' not in p or os.path.basename(f) == 'm_technik.py']   # nur das eigene Modul laden
import bauen; _g.glob = _o
import numpy as np; from bau import MATS; from asset import STOFFE; from PIL import Image, ImageDraw; import multiprocessing as mp
from embreex import rtcore_scene as rtcs; from embreex.mesh_construction import TriangleMesh
TEX = (np.asarray(Image.open(f'{ST}/Texturen/EH_Farbe.png').convert('RGB'), float) / 255) ** 2.2; BAU = os.environ['BAU']
def qm(q): x, y, z, w = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
def stell(a, t):
    P, N, U, C, F, K = [], [], [], [], [], []; o = 0
    def dazu(m, A=None, pv=0, tr=0): nonlocal o; p = m.P if A is None else (m.P - pv) @ A.T + pv + tr; n = m.N if A is None else m.N @ A.T; P.append(p); N.append(n); U.append(m.U); C.append(m.C); F.append(m.F + o); K.append(m.K); o += len(p)
    dazu(a.fest)
    for q in a.teile:
        if q['mo'] is None: dazu(q['m']); continue
        s = q['mo'](t); A = (qm(s['r']) if 'r' in s else np.eye(3)) @ np.diag(s['s']); dazu(q['m'], A, q['pivot'], s['t'])
    return [np.concatenate(x) for x in (P, N, U, C, F, K)]
def mal(a, o, w, h, name):
    P, N, U, C, F, K = stell(a, o.get('t', 0)); lo, hi = P.min(0), P.max(0); ce = (lo + hi) / 2; r = np.linalg.norm(hi - lo) / 2; d = np.array(o.get('dir', (.55, .42, 1)), float); d /= np.linalg.norm(d); zi = np.array(o.get('ziel', ce), float); fo = np.tan(np.radians(14)); auge = zi + d * r / np.sin(np.radians(14)) * .80 / min(1, w / h) / o.get('zoom', 1); X = np.cross([0, 1, 0], d); X /= np.linalg.norm(X); Y = np.cross(d, X); W, H = w * 2, h * 2
    if o.get('boden', 1) and a.boden: b = 40; y = min(0, lo[1]) if lo[1] > -.1 else lo[1]; n = len(P); P = np.vstack([P, [[-b, y, -b], [-b, y, b], [b, y, b], [b, y, -b]]]); N = np.vstack([N, np.tile([0, 1., 0], (4, 1))]); U = np.vstack([U, np.zeros((4, 2))]); C = np.vstack([C, np.tile([.10, .085, .07], (4, 1))]); F = np.vstack([F, [[n, n + 1, n + 2], [n, n + 2, n + 3]]]); K = np.r_[K, [-1, -1]]
    sc = rtcs.EmbreeScene(); TriangleMesh(sc, P[F].astype(np.float32)); x, y = np.meshgrid((np.arange(W) + .5) / W * 2 - 1, 1 - (np.arange(H) + .5) / H * 2); D = (-d + X * (x[..., None] * fo * w / h) + Y * (y[..., None] * fo)).reshape(-1, 3); D /= np.linalg.norm(D, axis=1, keepdims=True); O = np.tile(auge, (len(D), 1)); hit = sc.run(O.astype(np.float32), D.astype(np.float32), output=1); pid = hit['primID']; ok = pid >= 0; bild = np.tile([.045, .042, .05], (len(D), 1))
    f = F[pid[ok]]; u, v = hit['u'][ok][:, None], hit['v'][ok][:, None]; ip = lambda A: A[f[:, 0]] * (1 - u - v) + A[f[:, 1]] * u + A[f[:, 2]] * v; n = ip(N); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); q = ip(P); c = ip(C); t = ip(U); ti = TEX[(t[:, 1] * TEX.shape[0]).astype(int) % TEX.shape[0], (t[:, 0] * TEX.shape[1]).astype(int) % TEX.shape[1]]; k = K[pid[ok]]; hat = np.array([bool(STOFFE[m].get('tex')) for m in MATS] + [False])[k]; em = np.array([STOFFE[m].get('emissive', (0, 0, 0)) for m in MATS] + [(0, 0, 0)])[k]; alb = c * np.where(hat[:, None], ti, 1)
    fn = np.cross(P[f[:, 1]] - P[f[:, 0]], P[f[:, 2]] - P[f[:, 0]]); hinten = (fn * D[ok]).sum(1) > 0; n = np.where(((n * D[ok]).sum(1) > 0)[:, None] & ~hinten[:, None], n, n)
    L1 = np.array([.45, .75, .55]); L1 /= np.linalg.norm(L1); L1 = X * .5 + Y * .75 + d * .55; L1 /= np.linalg.norm(L1); L2 = -X * .8 + Y * .2 + d * .4; L2 /= np.linalg.norm(L2); sh = sc.run((q + n * 2e-3 * r).astype(np.float32), np.tile(L1, (len(q), 1)).astype(np.float32), query='OCCLUDED'); sh = np.where(np.asarray(sh) >= 0, .18, 1.0); li = (np.clip(n @ L1, 0, 1) * sh)[:, None] * np.array([2.3, 2.1, 1.85]) + np.clip(n @ L2, 0, 1)[:, None] * np.array([.35, .42, .6]) + (.42 + .22 * n[:, 1:2]) * np.array([1, 1.0, 1.1]); hv = L1 - D[ok]; hv /= np.linalg.norm(hv, axis=1, keepdims=True); gl = (np.clip((n * hv).sum(1), 0, 1) ** 40 * sh * .12)[:, None]
    f_ = alb * li + gl + em; f_[hinten & (k >= 0)] *= [1, .25, 1]; bild[ok] = f_; im = np.clip(bild * 1.05, 0, None); im = (im * (2.51 * im + .03)) / (im * (2.43 * im + .59) + .14); im = np.clip(im, 0, 1).reshape(H, W, 3).reshape(h, 2, w, 2, 3).mean((1, 3)) ** (1 / 2.2); I = Image.fromarray((im * 255).astype(np.uint8)); ImageDraw.Draw(I).text((6, h - 14), f'{name}  {int(a.tris())}', fill=(255, 255, 255)); return I
def job(j):
    (n, art), L, w, h = j; n, art, a, dt = bauen.eins((n, art))
    if a is None: return n, art, dt, None, None, []
    p = f'{ST}/Modelle/EH_{n}.glb' if art == 'voll' else f'{BAU}/stufen/EH_{n}_{art}.glb'; lo, hi = a.ganz().box(); a.einzeln(p); return n, art, int(a.tris()), lo.round(3).tolist(), hi.round(3).tolist(), [(i, mal(a, o, w, h, nm)) for i, o, nm in L]
if __name__ == '__main__':
    out, cols, w, h = arg[0], int(arg[1]), int(arg[2]), int(arg[3]); J = {}; i = 0; t0 = time.time()
    for s in arg[4:]:
        n, _, d = s.partition('@'); n, _, art = n.partition(':'); o = {}
        for q in d.split(';') if d else []: k, v = q.split('='); v = [float(x) for x in v.split(',')]; o[k] = v if len(v) > 1 else v[0]
        if n.startswith('nur/'): J.setdefault((n[4:], art or 'voll'), [] ); continue
        ts = o.pop('t', 0); 
        for t in ts if isinstance(ts, list) else [ts]: J.setdefault((n, art or 'voll'), []).append((i, {**o, 't': t}, f'{n}:{art or "voll"} t{t:g}')); i += 1
    B = {}
    with mp.get_context('fork').Pool(int(os.environ.get('PROZ', 2))) as p:
        for n, art, tri, lo, hi, L in p.imap_unordered(job, [(k, L, w, h) for k, L in J.items()]):
            print(n.ljust(20), art.ljust(4), tri, lo, hi, flush=True); B.update(dict(L))
    I = Image.new('RGB', (cols * w, -(-max(1, i) // cols) * h))
    for k, b in B.items(): I.paste(b, (k % cols * w, k // cols * h))
    if B: I.save(f'{S_}/outh/{out}.png')
    print('fertig', round(time.time() - t0, 1), 's', time.strftime('%H:%M:%S'))

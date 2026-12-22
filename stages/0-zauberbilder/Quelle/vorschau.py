"""Schnelle Vorschau ohne Browser (Strahlen mit Embree, einfache Beleuchtung):  python3 vorschau.py aus.png spalten b h Name[:q]:ex,ey,ez,t[,fov[,tx,ty[,gruss]]] …"""
import sys, pickle, os
from kern import *
from PIL import Image
from embreex import rtcore_scene as rtcs; from embreex.mesh_construction import TriangleMesh
BAU = os.environ['BAU']


def lage(s, t, gruss):
    M_ = []
    for e in s.T:
        o = stellung(e['b'], t)
        if e['n'] == 'Arm': o[5] += s.licht.get('gruss', [0, 0, 0])[2] * gruss
        A = np.eye(4); A[:3, :3] = rot(*np.degrees(o[3:6])) * o[6]; p = V(*e['p']); A[:3, 3] = p + o[:3] - A[:3, :3] @ p; M_.append(M_[e['e']] @ A if e['e'] > 0 else A)
    return np.array(M_)
def bild(name, W, H, ex, ey, ez, t, fov=50, tx=0, ty=0, gruss=0):
    n, _, st = name.partition('/'); s, f = (pickle.load(open(f'{BAU}/probe/{n}.pkl', 'rb')) if not st else (lambda x: (x[0], x[1][st]))(pickle.load(open(f'{BAU}/{n}.pkl', 'rb')))); MT = lage(s, t, gruss); tl, art = f['T'][:, 0].astype(int), f['T'][:, 1].astype(int); P = f['P'].copy(); pq = f['T'][:, 2:] / 255
    r = art == RAUCH; fr = (t * .085 + pq[r, 0]) % 1; P[r] = P[r] * (.35 + 1.5 * fr)[:, None] * (stufe(fr, 0, .1) * stufe(-fr, -1, -.72))[:, None] + np.stack([.22 * fr ** 2 * pq[r, 1] * 1.2, fr * pq[r, 1] * 1.2, 0 * fr], 1)
    r = art == FUNKE; fr = (t * .3 + pq[r, 0] * 7) % 1; w = pq[r, 0] * 40; P[r] = P[r] * (1 - fr)[:, None] + np.stack([np.cos(w) * .18 * fr, pq[r, 1] * (2.4 * fr - 2.2 * fr ** 2), np.sin(w) * .18 * fr], 1); r = art == STAUB; P[r] = 0
    P = np.einsum('nij,nj->ni', MT[tl][:, :3, :3], P) + MT[tl][:, :3, 3]; N = np.einsum('nij,nj->ni', MT[tl][:, :3, :3], f['N']); F = f['F']; ra = np.isin(art[F[:, 0]], (GOLD, KRISTALL, LACK)); E = V(ex, ey, ez); z = V(tx, ty, 0) - E; z /= np.linalg.norm(z); x = np.cross(z, [0, 1, 0]); x /= np.linalg.norm(x); y = np.cross(x, z); h = np.tan(np.radians(fov / 2)); X, Y = np.meshgrid((np.arange(W) + .5) / W * 2 - 1, 1 - (np.arange(H) + .5) / H * 2); D = (z + x * X[..., None] * h * W / H + y * Y[..., None] * h).reshape(-1, 3); D /= np.linalg.norm(D, axis=1, keepdims=True); C = np.tile(lin('#6a5442'), (len(D), 1)); k = -E[2] / D[:, 2]; q = E + D * k[:, None]; drin = (np.abs(q[:, 0]) < s.w / 2) & (np.abs(q[:, 1]) < s.h / 2) & (D[:, 2] < 0); li = {a: (lin(b) if isinstance(b, str) else np.array(b, float)) for a, b in s.licht.items()}; so = li['sonne'] / np.linalg.norm(li['sonne'])
    for wahl, maske in ((~ra, drin), (ra, np.ones(len(D), bool))):
        G = F[wahl]; sc = rtcs.EmbreeScene(); TriangleMesh(sc, P[G].astype(np.float32)); i = np.nonzero(maske)[0]; O = np.repeat(E[None], len(i), 0) if wahl[0] == ra[0] and not ra[0] or wahl is ra else np.repeat(E[None], len(i), 0); res = sc.run(O.astype(np.float32), D[i].astype(np.float32), output=1); tr = res['primID']; ok = tr >= 0; i, tr = i[ok], tr[ok]; u, v = res['u'][ok], res['v'][ok]; b = np.stack([1 - u - v, u, v], 1)[..., None]; T = G[tr]; n_ = (N[T] * b).sum(1); n_ /= np.maximum(np.linalg.norm(n_, axis=1, keepdims=True), 1e-9); c = (f['C'][T] * b).sum(1); a = art[T[:, 0]]; gl = (f['G'][T] * b[..., 0]).sum(1); unl = np.isin(a, (GLUT, RAUCH, FUNKE, FENSTER, LINIE, STERN, KRISTALL, STAUB, HIMMEL)); l = stufe(n_ @ so, -.45, .95)[:, None]; hh = so - D[i]; hh /= np.linalg.norm(hh, axis=1, keepdims=True); sp = np.maximum(0, (n_ * hh).sum(1)) ** (12 + 78 * gl) * gl ** 2; ganz_ = c * (li['schatten'] * (1 - l) + li['licht'] * l + li['himmel'] * .16 * (1 + n_[:, 1:2])) + li['licht'] * sp[:, None]; pz = (P[T] * b).sum(1)[:, 2]; fo = (li['dunst'] * stufe(-pz / 1.9, .35, 1))[:, None]; ganz_ = ganz_ * (1 - fo) + li['nebel'] * fo; rahm = np.isin(a, (GOLD, LACK)); ganz_[rahm] = c[rahm] * (.5 + .9 * np.maximum(0, n_[rahm] @ V(.2, .7, .7)))[:, None] + sp[rahm][:, None] * .4; back = (n_ * D[i]).sum(1) > .3; C[i] = np.where(unl[:, None], c, ganz_); C[i[back & ~unl]] *= .6
    C = np.clip(C, 0, 1); C = np.where(C < .0031308, C * 12.92, 1.055 * C ** (1 / 2.4) - .055); return (C.reshape(H, W, 3) * 255).astype(np.uint8)
if __name__ == '__main__':
    aus, sp, W, H = sys.argv[1], *map(int, sys.argv[2:5]); I = []
    for v in sys.argv[5:]: n, c = v.split(':'); I.append(np.asarray(Image.fromarray(bild(n, W * 3 // 2, H * 3 // 2, *map(float, c.split(',')))).resize((W, H), Image.LANCZOS)))
    while len(I) % sp: I.append(I[0] * 0)
    Image.fromarray(np.vstack([np.hstack(I[i:i + sp]) for i in range(0, len(I), sp)])).save(aus); print(aus)

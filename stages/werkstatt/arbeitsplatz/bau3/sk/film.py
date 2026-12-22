"""wesenmass.py – misst fertige Kreaturen: Lauftempo der Füße in m/s, Höhe am Ende des Todes, Länge der Clips."""
import json, struct, sys, numpy as np
T = {5126: 'f4', 5125: 'u4', 5123: 'u2', 5121: 'u1', 5122: 'i2', 5120: 'i1'}; K = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
def qm(q): x, y, z, w = q / np.linalg.norm(q); return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
import numba as nb, os
from PIL import Image, ImageDraw
@nb.njit(cache=False)
def ras(U,Z,F,V,n,tid,B,T,vorn):
    for t in range(len(F)):
        if (V[t]>0)!=vorn: continue
        a,b,c=F[t]; x0,y0,x1,y1,x2,y2=U[a,0]*n-.5,U[a,1]*n-.5,U[b,0]*n-.5,U[b,1]*n-.5,U[c,0]*n-.5,U[c,1]*n-.5; A=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if abs(A)<1e-9: continue
        for y in range(max(0,int(np.ceil(min(y0,y1,y2)))),min(n-1,int(np.floor(max(y0,y1,y2))))+1):
            for x in range(max(0,int(np.ceil(min(x0,x1,x2)))),min(n-1,int(np.floor(max(x0,x1,x2))))+1):
                u=((x1-x)*(y2-y)-(x2-x)*(y1-y))/A; v=((x2-x)*(y0-y)-(x0-x)*(y2-y))/A; w=1-u-v
                if u<-1e-9 or v<-1e-9 or w<-1e-9: continue
                z=u*Z[a]+v*Z[b]+w*Z[c]
                if z>T[y,x]: T[y,x]=z; tid[y,x]=t; B[y,x,0]=u; B[y,x,1]=v; B[y,x,2]=w
BILD = []
for p in sys.argv[2:]:
    b = open(p, 'rb').read(); l = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+l]); o = 28 + l; N = j['nodes']
    def acc(i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; n = K[a['type']]; d = np.dtype(T[a['componentType']]); st = v.get('byteStride') or d.itemsize * n; off = o + v.get('byteOffset', 0) + a.get('byteOffset', 0); return np.stack([np.frombuffer(b, d, n, off + k * st) for k in range(a['count'])]).astype(float) if st != d.itemsize * n else np.frombuffer(b, d, a['count'] * n, off).reshape(-1, n).astype(float)
    el = {c: i for i, n in enumerate(N) for c in n.get('children', [])}; sk = j['skins'][0]; J = sk['joints']; IB = acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
    P, Jn, Wt = [], [], []
    for n in N:
        if 'mesh' in n and 'skin' in n:
            for q in j['meshes'][n['mesh']]['primitives']: at = q['attributes']; P.append(acc(at['POSITION'])); Jn.append(acc(at['JOINTS_0']).astype(int)); w = acc(at['WEIGHTS_0']); Wt.append(w / w.sum(1, keepdims=True))
    P, Jn, Wt = map(np.concatenate, (P, Jn, Wt)); P1 = np.c_[P, np.ones(len(P))]
    def pose(an, t):
        L = {i: [np.array(n.get('translation', [0, 0, 0]), float), np.array(n.get('rotation', [0, 0, 0, 1]), float), np.array(n.get('scale', [1, 1, 1]), float)] for i, n in enumerate(N)}
        for c in an['channels']:
            s = an['samplers'][c['sampler']]; tt, vv = A[s['input']], A[s['output']]; k = {'translation': 0, 'rotation': 1, 'scale': 2}[c['target']['path']]; i = np.clip(np.searchsorted(tt, t) - 1, 0, len(tt) - 2); f = np.clip((t - tt[i]) / (tt[i + 1] - tt[i]), 0, 1); a, e = vv[i], vv[i + 1]
            if k == 1 and a @ e < 0: e = -e
            L[c['target']['node']][k] = a * (1 - f) + e * f
        W = {}
        def welt(i):
            if i in W: return W[i]
            t_, r_, s_ = L[i]; m = np.eye(4); m[:3, :3] = qm(r_) * s_; m[:3, 3] = t_; W[i] = (welt(el[i]) @ m) if i in el else m; return W[i]
        return welt
    A = {}
    for an in j['animations']:
        for s in an['samplers']:
            for k in ('input', 'output'): A.setdefault(s[k], acc(s[k]) if k == 'output' else acc(s[k])[:, 0])
    def haut(an, t, idx=slice(None)): w = pose(an, t); M = np.stack([w(q) @ IB[k] for k, q in enumerate(J)]); return np.einsum('ni,nijk,nk->nj', Wt[idx], M[Jn[idx]], P1[idx])[:, :3]
    print('==', p.split('/')[-1])
    C, F, off = [], [], 0
    for n in N:
        if 'mesh' in n and 'skin' in n:
            for q in j['meshes'][n['mesh']]['primitives']: v = len(acc(q['attributes']['POSITION'])); c = acc(q['attributes']['COLOR_0'])[:, :3].astype(float) if 'COLOR_0' in q['attributes'] else np.ones((v, 3)); C.append(c / (c.max() if c.max() > 2 else 1)); F.append(acc(q['indices']).reshape(-1, 3).astype(np.int64) + off); off += v
    C, F = np.concatenate(C), np.concatenate(F); n_ = 230; d = np.array(json.loads(os.environ.get('DIR', '[0.9,0.3,0.6]')), float); d /= np.linalg.norm(d); x = np.cross([0, 1, 0], d); x /= np.linalg.norm(x); y = np.cross(d, x)
    for wo in os.environ['WO'].split(','):
        cl, t0, dt, m, h, br = wo.split(':'); an = next(a for a in j['animations'] if a['name'] == cl)
        for f in range(int(m)):
            t = float(t0) + f * float(dt); X = haut(an, t); G = np.stack([X @ x, X @ y, X @ d], 1); g = 1 / float(br); uv = np.c_[G[:, 0] * g + .5, .5 - (G[:, 1] - float(h)) * g]; T = np.full((n_, n_), -1e9); tid = np.full((n_, n_), -1); BB = np.zeros((n_, n_, 3), np.float32); V = np.ones(len(F)); ras(uv, G[:, 2], F, V, n_, tid, BB, T, True)
            fn = np.cross(G[F[:, 1]] - G[F[:, 0]], G[F[:, 2]] - G[F[:, 0]]); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12); li = .35 + .65 * np.abs(fn @ np.array([.3, .5, .8])); im = np.full((n_, n_, 3), .30); a, b_ = np.where(tid >= 0); q = tid[a, b_]; im[a, b_] = (C[F[q]].mean(1) * li[q][:, None] * 1.3).clip(0, 1) ** .45
            I = Image.fromarray((im * 255).astype(np.uint8)); ImageDraw.Draw(I).text((4, 3), f'{cl} {t:.2f}', fill=(255, 255, 255)); BILD.append(np.asarray(I))
sp = int(os.environ.get('SP', 8))
while len(BILD) % sp: BILD.append(BILD[0] * 0)
Image.fromarray(np.concatenate([np.concatenate(BILD[i:i + sp], 1) for i in range(0, len(BILD), sp)], 0)).save(f'/tmp/claude-0/s/770833075347/scratchpad/outh/{sys.argv[1]}.png')

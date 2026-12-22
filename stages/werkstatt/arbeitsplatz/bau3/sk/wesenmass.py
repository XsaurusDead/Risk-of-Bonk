"""wesenmass.py – misst fertige Kreaturen: Lauftempo der Füße in m/s, Höhe am Ende des Todes, Länge der Clips."""
import json, struct, sys, numpy as np
T = {5126: 'f4', 5125: 'u4', 5123: 'u2', 5121: 'u1', 5122: 'i2', 5120: 'i1'}; K = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
def qm(q): x, y, z, w = q / np.linalg.norm(q); return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
for p in sys.argv[1:]:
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
    print('==', p.split('/')[-1]); sub = np.linspace(0, len(P) - 1, 4000).astype(int)
    for an in j['animations']:
        D = max(A[s['input']][-1] for s in an['samplers']); z = f"{an['name']:22s} {D:.2f} s"
        if an['name'] in ('Move', 'Walk'):
            fe = [q for q in J if any(x in N[q]['name'].lower() for x in ('foot', 'fuss', 'pfote', 'toe', 'tarsus', 'spitze', 'zeh'))]; ts = np.linspace(0, D, 61); X = np.array([[pose(an, t)(q)[:3, 3] for q in fe] for t in ts]) if fe else None
            if not fe:   # keine benannten Füße: tiefste Punkte der Haut
                R0 = haut(an, 0); lo = np.where(P[:, 1] < P[:, 1].min() + .02 * np.ptp(P[:, 1]) + .004)[0]; lo = lo[np.linspace(0, len(lo) - 1, min(60, len(lo))).astype(int)]; Y = np.stack([haut(an, t, lo) for t in ts]); vv = np.diff(Y, axis=0) / np.diff(ts)[:, None, None]; st = Y[:-1, :, 1] < .012 + Y[:, :, 1].min(0); q = -vv[..., 2][st]; q = q[q > 0]
                z += f'  Bodentempo der Sohlen {np.median(q) if len(q) else 0:.2f}'
            if fe:
                v = np.diff(X, axis=0) / np.diff(ts)[:, None, None]; r = []
                for f in range(len(fe)): y = X[:-1, f, 1]; st = y < y.min() + .22 * (y.max() - y.min() + 1e-6); r.append(-np.median(v[st, f, 2]))
                z += '  Bodentempo je Fuß ' + ' '.join(f'{q:.2f}' for q in r)
        if an['name'] in ('Death', 'Idle'): V = haut(an, D, sub); z += f'  Ende: y {V[:,1].min():.2f} … {V[:,1].max():.2f}, Mitte {V[:,1].mean():.2f}'
        print('  ' + z)

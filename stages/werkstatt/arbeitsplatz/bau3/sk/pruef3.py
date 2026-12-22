"""pruef3.py – prüft die Stufen gegen die volle Fassung: Drehpunkte und Lage beweglicher Teile, gestreckte Holz-Bildkoordinaten, Stoffnamen."""
import json, struct, glob, os, re, sys, collections, numpy as np
B = os.environ['B']; M = '/home/user/Risk-of-Bonk/stages/3-erzherz'; T = {5126: 'f4', 5125: 'u4', 5123: 'u2', 5121: 'u1'}; K = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
def lade(p):
    b = open(p, 'rb').read(); l = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + l]); o = 20 + l + 8
    def acc(i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; q = np.frombuffer(b, T[a['componentType']], a['count'] * K[a['type']], o + v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(a['count'], -1); return q
    R = []
    for n in j['nodes']:
        if 'mesh' not in n: continue
        t = np.array(n.get('translation', [0, 0, 0]), float)
        for p_ in j['meshes'][n['mesh']]['primitives']:
            at = p_['attributes']; F = acc(p_['indices']).reshape(-1, 3).astype(int); uv = acc(at['TEXCOORD_0']).astype(float) if 'TEXCOORD_0' in at else None
            R.append(dict(name=n['name'], ex=n.get('extras') or {}, P=acc(at['POSITION']).astype(float) + t, F=F, uv=uv, mat=j['materials'][p_['material']]['name'], col=acc(at['COLOR_0']) if 'COLOR_0' in at else None))
    return R
mats = collections.Counter(); schief = []; streck = []
for p in sorted(glob.glob(B + '/stufen/EH_*_*.glb')):
    m = re.match(r'EH_(.+)_(pc|pcm|pcf|q|qm|qf)\.glb$', os.path.basename(p))
    if not m: continue
    n, art = m.groups(); v = f'{M}/Modelle/EH_{n}.glb'; v = v if os.path.exists(v) else f'{B}/stufen/EH_{n}.glb'
    if not os.path.exists(v): continue
    A = lade(p); V = lade(v)
    for x in A: mats[x['mat']] += 1
    vb = [(tuple(np.round(x['ex']['drehpunkt'], 3)), x['P'].min(0), x['P'].max(0)) for x in V if x['ex'].get('mov')]; lo = np.min([x['P'].min(0) for x in V], 0); hi = np.max([x['P'].max(0) for x in V], 0)
    for x in A:
        l, h = x['P'].min(0), x['P'].max(0)
        if (l < lo - .06).any() or (h > hi + .06).any(): schief.append((n, art, x['name'], 'ragt aus der Hülle', np.round(np.maximum(lo - l, h - hi).max(), 2)))
        if x['ex'].get('mov'):
            dp = np.array(x['ex']['drehpunkt']); c = min(vb, key=lambda q: np.abs(np.array(q[0]) - dp).sum() + .2 * np.abs((q[1] + q[2] - l - h) / 2).sum()) if vb else None
            if c is None or np.abs(np.array(c[0]) - dp).max() > .05 or np.abs((c[1] + c[2] - l - h) / 2).max() > .12: schief.append((n, art, x['name'], dp.round(2).tolist(), 'Mitte', ((l + h) / 2).round(2).tolist(), 'voll', None if c is None else ((c[1] + c[2]) / 2).round(2).tolist()))
        if x['uv'] is not None and x['mat'] == 'EH_Atlas':
            q = x['uv'][x['F']] * 2048; r = x['P'][x['F']]; y = q[..., 1].mean(1) % 2048; d = y < 448
            if d.any():
                q, r = q[d], r[d]; e1, e2 = r[:, 1] - r[:, 0], r[:, 2] - r[:, 0]; L1 = np.linalg.norm(e1, axis=1) + 1e-9; t1 = e1 / L1[:, None]; nn = np.cross(e1, e2); ar = np.linalg.norm(nn, axis=1); t2 = np.cross(nn / (ar[:, None] + 1e-12), t1)
                x2, y2 = (e2 * t1).sum(1), (e2 * t2).sum(1) + 1e-9; u1, u2 = q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]; J = np.stack([u1 / L1[:, None], (u2 - u1 * (x2 / L1)[:, None]) / y2[:, None]], -1); s = np.linalg.svd(J, compute_uv=False); ok = ar > 1e-7; bad = ok & (s[:, 1] < 120) ; fl = ar[bad].sum() / 2
                if fl > .02 and ar[bad].sum() / ar[ok].sum() > .06: streck.append((round(fl, 3), f'{ar[bad].sum() / ar[ok].sum():.0%}', n, art, x['name'], 'px/m', int(np.median(s[ok, 0])), int(np.median(s[ok, 1]))))
print('Stoffe', dict(mats)); print('Lage:'); [print(' ', *x) for x in schief]; print('Holz gestreckt (m²):'); [print(' ', *x) for x in sorted(streck, reverse=True)[:40]]

"""Einzelne Bewegungen einer fertigen Kreatur neu rechnen, ohne das Modell neu zu bauen:
python3 clipbau.py <Stage-Ordner> <Name> Clip,Clip,…  – ersetzt oder ergänzt die Clips in Modelle/Kreaturen/<Name>.glb und $BAU/kreaturen/<Name>.glb, <Name>Quest.glb"""
import sys, os, glob, importlib, json, struct, numpy as np
HIER = os.path.dirname(os.path.abspath(__file__)); ST = os.path.abspath(sys.argv[1]); sys.path[:0] = [HIER, os.path.join(ST, 'Quelle')]
import stage, wteile
for f in sorted(glob.glob(os.path.join(ST, 'Quelle', 'k_*.py'))): importlib.import_module(os.path.basename(f)[:-3])
from gltf import qfix
BAU = os.environ.get('BAU', os.path.join(ST, 'Bau')); n, wahl = sys.argv[2], sys.argv[3].split(',')
w = wteile.REG[n]['fn'](); fehlt = [c for c in wahl if c not in w.clips]
if fehlt: sys.exit(f'{n}: diese Clips gibt es nicht: {fehlt}; vorhanden: {sorted(w.clips)}')
w.clips = {k: w.clips[k] for k in {*wahl, *({'Death'} & set(w.clips))}}; w.federn(); w.clips = {k: w.clips[k] for k in wahl}; f_ = 1.0 / w.mal


def kanaele(c, nr):
    t = c['t']; aus = []
    for b in w.K:
        q = c['rot'].get(b)
        if q is not None and np.abs(q - q[0]).max() > 1e-5: aus.append((nr[b], 'rotation', t, np.array(qfix(list(q)))))
        elif q is not None and abs(q[0][3]) < .999999: aus.append((nr[b], 'rotation', t[[0, -1]], np.array([q[0], q[0]])))
        for d, art in ((c['pos'], 'translation'), (c['scl'], 'scale')):
            v = d.get(b)
            if v is not None and np.abs(v - (w.ruhe(b) if art == 'translation' else 1)).max() > 1e-6 * w.gr: aus.append((nr[b], art, t, v * (f_ if art == 'translation' else 1)))
    return aus


for p in (f'{ST}/Modelle/Kreaturen/{n}.glb', f'{BAU}/kreaturen/{n}.glb', f'{BAU}/kreaturen/{n}Quest.glb'):
    B = open(p, 'rb').read(); L = struct.unpack('<I', B[12:16])[0]; j = json.loads(B[20:20 + L]); bl = struct.unpack('<I', B[20 + L:24 + L])[0]; D = bytearray(B[28 + L:28 + L + bl]); nr = {k['name']: i for i, k in enumerate(j['nodes']) if 'name' in k}; f = [b for b in w.K if b not in nr]
    if f: sys.exit(f'{p}: Knochen fehlen {f}')
    def acc(a, art, mm=False):
        while len(D) % 4: D.append(0)
        a = np.ascontiguousarray(a, np.float32); j['bufferViews'].append({'buffer': 0, 'byteOffset': len(D), 'byteLength': a.nbytes}); D.extend(a.tobytes()); A = {'bufferView': len(j['bufferViews']) - 1, 'componentType': 5126, 'count': len(a), 'type': art}
        if mm: A['min'], A['max'] = [float(a.min())], [float(a.max())]
        j['accessors'].append(A); return len(j['accessors']) - 1
    j['animations'] = [a for a in j['animations'] if a['name'] not in w.clips]
    for nm, c in w.clips.items():
        S, C, Z = [], [], {}
        for k, art, t, v in kanaele(c, nr):
            z = np.asarray(t, np.float32).tobytes(); Z.setdefault(z, None); Z[z] = acc(t, 'SCALAR', True) if Z[z] is None else Z[z]
            S.append({'input': Z[z], 'output': acc(v, 'VEC4' if art == 'rotation' else 'VEC3'), 'interpolation': 'LINEAR'}); C.append({'sampler': len(S) - 1, 'target': {'node': k, 'path': art}})
        j['animations'].append({'name': nm, 'samplers': S, 'channels': C})
    # Reste ersetzter Clips entfernen: nur benutzte Teile behalten
    ben = set(); [ben.update(q['attributes'].values()) or ('indices' in q and ben.add(q['indices'])) for m in j['meshes'] for q in m['primitives']]; [ben.add(s['inverseBindMatrices']) for s in j.get('skins', [])]; [ben.update((s['input'], s['output'])) for a in j['animations'] for s in a['samplers']]
    neu, N, V, AA = {}, bytearray(), [], []; vn = {}
    def sicht(i):
        if i in vn: return vn[i]
        v = dict(j['bufferViews'][i]); o = v.get('byteOffset', 0)
        while len(N) % 4: N.append(0)
        d = D[o:o + v['byteLength']]; v['byteOffset'] = len(N); N.extend(d); V.append(v); vn[i] = len(V) - 1; return vn[i]
    for i in sorted(ben): a = dict(j['accessors'][i]); a['bufferView'] = sicht(a['bufferView']); AA.append(a); neu[i] = len(AA) - 1
    for im in j.get('images', []): im['bufferView'] = sicht(im['bufferView'])
    for m in j['meshes']:
        for q in m['primitives']: q['attributes'] = {k: neu[v] for k, v in q['attributes'].items()}; q.update({'indices': neu[q['indices']]} if 'indices' in q else {})
    for s in j.get('skins', []): s['inverseBindMatrices'] = neu[s['inverseBindMatrices']]
    for a in j['animations']:
        for s in a['samplers']: s['input'], s['output'] = neu[s['input']], neu[s['output']]
    while len(N) % 4: N.append(0)
    j['accessors'], j['bufferViews'] = AA, V; j['buffers'] = [{'byteLength': len(N)}]; J = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode(); J += b' ' * (-len(J) % 4)
    open(p, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(J) + len(N)) + struct.pack('<I4s', len(J), b'JSON') + J + struct.pack('<I4s', len(N), b'BIN\0') + N); print(os.path.basename(p), len(B) // 1024, '->', (28 + len(J) + len(N)) // 1024, 'kB', len(j['animations']), 'Clips')

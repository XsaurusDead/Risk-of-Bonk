"""Einzelne Bewegungen neu rechnen und in die vier fertigen Drachendateien setzen, ohne das Modell anzufassen:
python3 clipneu.py Clip,Clip,…     (Clips aus anim.py; ersetzt gleichnamige, hängt neue an)"""
import json, os, struct, sys
import numpy as np
import anim
from skelett import IDX
ORT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'v2', 'assets', 'creatures')
WAHL = set(sys.argv[1].split(',')); JE = {}
alle = list(anim.CLIPS); anim.CLIPS[:] = [c for c in alle if c[0] in WAHL]
if WAHL - {c[0] for c in alle}: sys.exit(f'unbekannt: {WAHL - {c[0] for c in alle}}')

for datei, form, fps in (('Azgoroth', 'L', 30), ('AzgorothQuest', 'L', 20), ('AzgorothPhoenix', 'P', 30), ('AzgorothPhoenixQuest', 'P', 20)):
    p = os.path.join(ORT, datei + '.glb'); B = open(p, 'rb').read(); L = struct.unpack('<I', B[12:16])[0]; j = json.loads(B[20:20 + L]); D = B[28 + L:]
    nr = {k['name']: i for i, k in enumerate(j['nodes']) if k.get('name') in IDX}; neu = JE.setdefault((form, fps), None) or anim.sample(fps, form); JE[form, fps] = neu
    j['animations'] = [a for a in j['animations'] if a['name'] not in {c['name'] for c in neu}]
    # nur noch benutzte Daten übernehmen, dann die neuen Bewegungen anhängen
    N, V, A, vn, an = bytearray(), [], [], {}, {}
    def sicht(i):
        if i not in vn: v = dict(j['bufferViews'][i]); o = v.get('byteOffset', 0); N.extend(b'\0' * (-len(N) % 4)); v['byteOffset'] = len(N); N.extend(D[o:o + v['byteLength']]); V.append(v); vn[i] = len(V) - 1
        return vn[i]
    def zug(i):
        if i not in an: a = dict(j['accessors'][i]); a['bufferView'] = sicht(a['bufferView']); A.append(a); an[i] = len(A) - 1
        return an[i]
    for m in j['meshes']:
        for q in m['primitives']: q['attributes'] = {k: zug(i) for k, i in q['attributes'].items()}; q['indices'] = zug(q['indices'])
    for s in j['skins']: s['inverseBindMatrices'] = zug(s['inverseBindMatrices'])
    for a in j['animations']:
        for s in a['samplers']: s['input'], s['output'] = zug(s['input']), zug(s['output'])
    for im in j.get('images', []): im['bufferView'] = sicht(im['bufferView'])
    def acc(a, ct, typ, norm=False, mm=False):
        N.extend(b'\0' * (-len(N) % 4)); a = np.ascontiguousarray(a); V.append({'buffer': 0, 'byteOffset': len(N), 'byteLength': a.nbytes}); N.extend(a.tobytes()); q = {'bufferView': len(V) - 1, 'componentType': ct, 'count': len(a), 'type': typ}
        if norm: q['normalized'] = True
        if mm: q['min'], q['max'] = [float(a.min())], [float(a.max())]
        A.append(q); return len(A) - 1
    for c in neu:
        S, C, Z = [], [], {}
        def zeit(t): t = np.asarray(t, np.float32); k = t.tobytes(); Z.setdefault(k, None); Z[k] = acc(t, 5126, 'SCALAR', mm=True) if Z[k] is None else Z[k]; return Z[k]
        for b, q in c['rot'].items():
            if b in nr: t = c['times'] if len(q) == len(c['times']) else c['times'][[0, -1]]; S.append({'input': zeit(t), 'output': acc(np.round(np.clip(np.asarray(q), -1, 1) * 32767).astype(np.int16), 5122, 'VEC4', True)}); C.append({'sampler': len(S) - 1, 'target': {'node': nr[b], 'path': 'rotation'}})
        for d, art in ((c['pos'], 'translation'), (c['scl'], 'scale')):
            for b, v in d.items():
                if b in nr: S.append({'input': zeit(c['times']), 'output': acc(np.asarray(v, np.float32), 5126, 'VEC3')}); C.append({'sampler': len(S) - 1, 'target': {'node': nr[b], 'path': art}})
        j['animations'].append({'name': c['name'], 'samplers': S, 'channels': C})
    N.extend(b'\0' * (-len(N) % 4)); j['accessors'], j['bufferViews'], j['buffers'] = A, V, [{'byteLength': len(N)}]; J = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode(); J += b' ' * (-len(J) % 4)
    open(p, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(J) + len(N)) + struct.pack('<I4s', len(J), b'JSON') + J + struct.pack('<I4s', len(N), b'BIN\0') + N); print(datei, len(B) // 1024, '->', (28 + len(J) + len(N)) // 1024, 'kB', len(j['animations']), 'Bewegungen:', ' '.join(c['name'] for c in neu))

"""Kit aus den fertigen Einzelstufen (…_pc.glb, _pcf.glb, _q.glb …) zusammensetzen, ohne neu zu bauen.  python3 kitaus.py  (Umgebung aus st.sh 4)"""
import sys, os, glob, json, struct, importlib, io
import numpy as np
ST = '/home/user/Risk-of-Bonk/stages/4-duenenglanz'; W = '/home/user/Risk-of-Bonk/stages/werkstatt'; S0 = '/tmp/claude-0/s/770833075347/scratchpad'; BAU = f'{S0}/bau4'
sys.path[:0] = [W, f'{ST}/Quelle']
import stage, bau, asset, teile, ding
from gltf import GLB
from PIL import Image
for f in sorted(glob.glob(f'{ST}/Quelle/m_*.py')): importlib.import_module(os.path.basename(f)[:-3])
PFX = stage.PFX; ART = {5126: '<f4', 5120: 'i1', 5121: 'u1', 5123: '<u2', 5122: '<i2', 5125: '<u4'}; NACH = {d['name']: k for k, d in asset.STOFFE.items()}
def neuste(n, s):
    L = [p for d in (f'{S0}/bau4', *glob.glob(f'{S0}/bau4_*')) for p in glob.glob(f'{d}/stufen/{PFX}_{n}_{s}.glb')]; return max(L, key=os.path.getmtime) if L else None
def lies(p):
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); o = 28 + n
    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = np.dtype(ART[a['componentType']]); k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]; st = v.get('byteStride') or t.itemsize * k
        x = np.ndarray((a['count'], k), t, b, o + v.get('byteOffset', 0) + a.get('byteOffset', 0), (st, t.itemsize)).astype(np.float64 if k > 1 else np.int64)
        return x / {5120: 127., 5121: 255., 5123: 65535.}[a['componentType']] if a.get('normalized') else x
    return j, acc
def rein(g, c, p, name, dreieck):
    j, acc = lies(p); r = j['nodes'][j['scenes'][0]['nodes'][0]]; fest, kids = {}, []
    for q in r['children']:
        x = j['nodes'][q]; nm = x.get('name', ''); t = np.array(x.get('translation', (0, 0, 0)), float); pr = []
        for a in j['meshes'][x['mesh']]['primitives']:
            A = a['attributes']; stoff = NACH[j['materials'][a['material']]['name']]; i = acc(a['indices']).ravel()
            if stoff in ('laub', 'gras') and (nm.endswith('_Fest') or '_Wind' in nm): i = i[:len(i) // 2]   # Rückseiten gibt es nur in den Einzeldateien
            pr.append(dict(pos=acc(A['POSITION']) + t, nrm=acc(A['NORMAL']), uv=acc(A['TEXCOORD_0']) if 'TEXCOORD_0' in A else None, col=acc(A['COLOR_0'])[:, :3], col16=True, idx=i, stoff=stoff)); dreieck[0] += len(i) // 3
        if nm.endswith('_Fest') or '_Wind' in nm:
            for z in pr: fest.setdefault(z['stoff'], []).append(z)
        else: kids.append((nm.replace(PFX + '_' + name.split('@')[0], PFX + '_' + name.split('@')[0] + name.split('@')[1]), pr, x.get('extras')))
    n = PFX + '_' + name.replace('@', ''); K = []
    if fest:
        P = []
        for k, L in fest.items():
            o = np.cumsum([0] + [len(z['pos']) for z in L]); P.append(dict(pos=np.vstack([z['pos'] for z in L]), nrm=np.vstack([z['nrm'] for z in L]), uv=np.vstack([z['uv'] for z in L]) if L[0]['uv'] is not None else None, col=np.vstack([z['col'] for z in L]), col16=True, idx=np.concatenate([z['idx'] + a for z, a in zip(L, o)]), mat=c(k)))
        K.append(g.node(None, g.mesh(None, P)))
    for nm, pr, ex in kids:
        for z in pr: z['mat'] = c(z.pop('stoff'))
        K.append(g.node(nm, g.mesh(None, pr), extras=ex))
    g.node(n, None, children=K, extras=r.get('extras'), root=True)
def bilder(px, qual, relief):
    out = {}
    for n in [PFX + '_Farbe'] + ([PFX + '_Relief'] if relief else []): b = io.BytesIO(); Image.open(f'{ST}/Texturen/{n}.png').convert('RGB').resize((px, px), Image.LANCZOS).save(b, 'WEBP', quality=qual, method=4); out[n] = b.getvalue()
    return out
os.makedirs(f'{BAU}/kit', exist_ok=True); fehlt = {}
for art, datei, px, ql, rl in (('pc', f'{stage.NAME}.glb', 2048, 86, True), ('q', f'{stage.NAME}_mobil.glb', 1024, 84, False)):
    g = GLB(f'{stage.TITEL} / Runenwaechter'); B = bilder(px, ql, rl); T = {}
    def tex(n):
        if n not in T: T[n] = g.textur(B[n], 'image/webp', name=n)
        return T[n]
    c = ding.stoffe(g, lambda: tex(PFX + '_Farbe'), (lambda: tex(PFX + '_Relief')) if rl else None); z = [0]; m = 0
    for n, e in teile.REG.items():
        if e['kit'] == 'einzeln': continue
        for s, e2 in ((art, ''), (art + 'm', '_mittel'), (art + 'f', '_fern')):
            if s not in ['pc', 'q'] + {0: [], 1: ['pcm', 'pcf', 'qm', 'qf'], 2: ['pcf', 'qf']}[e['k'].get('stufen', 0)]: continue
            p = neuste(n, s) or (neuste(n, 'q') if n == 'Pyramide' else None)   # Ersatz, bis die Fernfassung gebaut ist
            if not p: fehlt.setdefault(n, []).append(s); continue
            rein(g, c, p, n + '@' + e2, z); m += 1
    g.save(f'{BAU}/kit/{datei}'); print(datei, m, 'Bausteine', z[0], 'Dreiecke', os.path.getsize(f'{BAU}/kit/{datei}') // 1024, 'KB')
print('fehlt:', ' '.join(f'{k}({",".join(v)})' for k, v in fehlt.items()))

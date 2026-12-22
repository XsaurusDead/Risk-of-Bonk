"""Probekit aus einzelnen Stufen-Dateien: verbinde.py <ziel> <art pc|q> <Ordner …>  (Bilder aus dem ersten Ordner)"""
import sys, os, json, struct, glob, re, io
from PIL import Image
ziel, art, *O = sys.argv[1:]; Z = dict(asset={'version': '2.0'}, scene=0, scenes=[{'nodes': []}], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], images=[], textures=[], samplers=[], animations=[], extensionsUsed=[]); BIN = bytearray(); mat = {}; da = {}
for o in O:
    for f in glob.glob(f'{o}/EH_*_{art}*.glb'):
        n, s = re.match(r'(.+)_((?:pc|q)[mf]?)\.glb$', os.path.basename(f)).groups()
        if s.rstrip('mf') == art: da[(n, s)] = f
bild = {}
def tex(name):
    if name not in bild:
        b = io.BytesIO(); Image.open(f'{O[0]}/{name}.jpg').convert('RGB').resize((2048 if art == 'pc' else 1024,) * 2).save(b, 'WEBP', quality=84); b = b.getvalue()
        while len(BIN) % 4: BIN.append(0)
        Z['bufferViews'].append(dict(buffer=0, byteOffset=len(BIN), byteLength=len(b))); BIN.extend(b); Z['images'].append(dict(name=name, mimeType='image/webp', bufferView=len(Z['bufferViews']) - 1)); Z['samplers'] = Z['samplers'] or [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 10497, 'wrapT': 10497}]
        Z['textures'].append(dict(sampler=0, extensions={'EXT_texture_webp': {'source': len(Z['images']) - 1}})); bild[name] = len(Z['textures']) - 1
    return bild[name]
for (n, s), f in sorted(da.items()):
    b = open(f, 'rb').read(); jl = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + jl]); bn = b[28 + jl:]
    while len(BIN) % 4: BIN.append(0)
    bo = len(BIN); BIN.extend(bn); vo = len(Z['bufferViews']); ao = len(Z['accessors']); no = len(Z['nodes']); mo = len(Z['meshes'])
    for e in J.get('extensionsUsed', []): Z['extensionsUsed'].append(e) if e not in Z['extensionsUsed'] else None
    for v in J['bufferViews']: v['byteOffset'] = v.get('byteOffset', 0) + bo; Z['bufferViews'].append(v)
    for a in J['accessors']: a['bufferView'] += vo; Z['accessors'].append(a)
    mm = []
    for m in J.get('materials', []):
        if m['name'] not in mat:
            def geh(x):
                for k, v in list(x.items()):
                    if isinstance(v, dict):
                        if 'index' in v and k.endswith('Texture'):
                            t = J['textures'][v['index']]; q = t.get('source', t.get('extensions', {}).get('EXT_texture_webp', {}).get('source')); im = J['images'][q]; v['index'] = tex(im.get('name') or os.path.splitext(im['uri'])[0])
                        geh(v)
            if art == 'q': m.pop('normalTexture', None)
            geh(m); mat[m['name']] = len(Z['materials']); Z['materials'].append(m)
        mm.append(mat[m['name']])
    for m in J['meshes']:
        for p in m['primitives']:
            p['attributes'] = {k: v + ao for k, v in p['attributes'].items()}
            if 'indices' in p: p['indices'] += ao
            if 'material' in p: p['material'] = mm[p['material']]
        Z['meshes'].append(m)
    z = {'m': '_mittel', 'f': '_fern'}.get(s[len(art):], '')
    for i, k in enumerate(J['nodes']):
        if 'mesh' in k: k['mesh'] += mo
        if 'children' in k: k['children'] = [c + no for c in k['children']]
        Z['nodes'].append(k)
    for i in J['scenes'][0]['nodes']: Z['nodes'][no + i]['name'] = n + z; Z['scenes'][0]['nodes'].append(no + i)
if 'EXT_texture_webp' not in Z['extensionsUsed']: Z['extensionsUsed'].append('EXT_texture_webp')
Z = {k: v for k, v in Z.items() if v != [] }; Z['buffers'] = [{'byteLength': len(BIN)}]; js = json.dumps(Z, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); BIN += b'\0' * (-len(BIN) % 4)
open(ziel, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(js) + len(BIN)) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(BIN), b'BIN\0') + BIN); print(ziel, len(da), 'Knoten', sorted(mat), round(len(BIN) / 1e6, 1), 'MB')

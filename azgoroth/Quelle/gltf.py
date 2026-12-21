"""Minimaler GLB-Schreiber für Raureif (Runenwächter 2). Nur numpy, keine weiteren Abhängigkeiten."""
import json, struct
import numpy as np

FLOAT, U8, U16, U32 = 5126, 5121, 5123, 5125
TYPES = {1: 'SCALAR', 2: 'VEC2', 3: 'VEC3', 4: 'VEC4', 16: 'MAT4'}


class GLB:
    def __init__(self, generator='Raureif / Runenwaechter'):
        self.j = {'asset': {'version': '2.0', 'generator': generator}, 'scene': 0, 'scenes': [{'nodes': []}],
                  'nodes': [], 'meshes': [], 'accessors': [], 'bufferViews': [], 'materials': []}
        self.bin = bytearray()
        self.ext = set()

    # ------------------------------------------------------------------ Puffer
    def _view(self, data: bytes, target=None):
        while len(self.bin) % 4: self.bin += b'\0'
        bv = {'buffer': 0, 'byteOffset': len(self.bin), 'byteLength': len(data)}
        if target: bv['target'] = target
        self.bin += data
        self.j['bufferViews'].append(bv)
        return len(self.j['bufferViews']) - 1

    def acc(self, arr, ctype=FLOAT, normalized=False, target=None, minmax=False):
        arr = np.asarray(arr)
        n = 1 if arr.ndim == 1 else arr.shape[1]
        dt = {FLOAT: np.float32, U8: np.uint8, U16: np.uint16, U32: np.uint32, 5122: np.int16, 5120: np.int8}[ctype]
        a = np.ascontiguousarray(arr.astype(dt))
        bv = self._view(a.tobytes(), target)
        A = {'bufferView': bv, 'componentType': ctype, 'count': int(a.shape[0]), 'type': TYPES[n]}
        if normalized: A['normalized'] = True
        if minmax:
            mn = a.reshape(a.shape[0], -1).min(0); mx = a.reshape(a.shape[0], -1).max(0)
            A['min'] = [float(x) for x in mn]; A['max'] = [float(x) for x in mx]
        self.j['accessors'].append(A)
        return len(self.j['accessors']) - 1

    # ------------------------------------------------------------------ Materialien, Texturen
    def material(self, name, color=(1, 1, 1, 1), emissive=(0, 0, 0), rough=0.85, metal=0.0, double=False,
                 unlit=False, blend=False, base_tex=None, emis_tex=None, vertex_colors=True):
        m = {'name': name, 'pbrMetallicRoughness': {'metallicFactor': metal, 'roughnessFactor': rough}}
        if tuple(color) != (1, 1, 1, 1): m['pbrMetallicRoughness']['baseColorFactor'] = list(color)
        if any(emissive): m['emissiveFactor'] = [float(min(1, e)) for e in emissive]
        if max(emissive or [0]) > 1:
            m.setdefault('extensions', {})['KHR_materials_emissive_strength'] = {'emissiveStrength': float(max(emissive))}
            m['emissiveFactor'] = [float(e / max(emissive)) for e in emissive]
            self.ext.add('KHR_materials_emissive_strength')
        if double: m['doubleSided'] = True
        if unlit:
            m.setdefault('extensions', {})['KHR_materials_unlit'] = {}; self.ext.add('KHR_materials_unlit')
        if blend: m['alphaMode'] = 'BLEND'
        elif unlit: m['alphaMode'] = 'OPAQUE'
        if base_tex is not None: m['pbrMetallicRoughness']['baseColorTexture'] = {'index': base_tex}
        if emis_tex is not None:
            m['emissiveTexture'] = {'index': emis_tex}; m['emissiveFactor'] = [0.95, 0.95, 0.95]
        self.j['materials'].append(m)
        return len(self.j['materials']) - 1

    def png_texture(self, png_bytes, nearest=True):
        bv = self._view(png_bytes)
        self.j.setdefault('images', []).append({'bufferView': bv, 'mimeType': 'image/png'})
        if 'samplers' not in self.j:
            f = 9728 if nearest else 9729
            self.j['samplers'] = [{'magFilter': f, 'minFilter': f, 'wrapS': 33071, 'wrapT': 33071}]
        self.j.setdefault('textures', []).append({'sampler': 0, 'source': len(self.j['images']) - 1})
        return len(self.j['textures']) - 1

    # ------------------------------------------------------------------ Meshes
    def mesh(self, name, prims):
        """prims: Liste von dicts mit pos (N,3), nrm, col (N,3|4 float), uv, joints, weights, idx, mat, targets [(dpos, dnrm)]"""
        out = []
        for p in prims:
            p = dict(p)
            if p.get('idx') is None and not p.get('nodedupe'):
                # gleiche Ecken (Position, Normale, Farbe, UV, Gelenke) zusammenlegen und indizieren
                cols = [np.asarray(p['pos'], np.float64)]
                for k in ('nrm', 'col', 'uv', 'joints', 'weights'):
                    if p.get(k) is not None: cols.append(np.asarray(p[k], np.float64).reshape(len(cols[0]), -1))
                key = np.round(np.hstack(cols), 5)
                _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
                for k in ('pos', 'nrm', 'col', 'uv', 'joints', 'weights'):
                    if p.get(k) is not None: p[k] = np.asarray(p[k])[first]
                if p.get('targets'): p['targets'] = [(np.asarray(d)[first], None if n is None else np.asarray(n)[first]) for d, n in p['targets']]
                p['idx'] = inv.ravel()
            at = {'POSITION': self.acc(p['pos'], FLOAT, target=34962, minmax=True)}
            if p.get('nrm') is not None and p.get('klein'):   # Normalen als Bytes, UV als 16 Bit (KHR_mesh_quantization)
                n4 = np.zeros((len(p['nrm']), 4)); n4[:, :3] = p['nrm']; at['NORMAL'] = self.acc(np.round(n4 * 127), 5120, True, 34962); self.j['accessors'][-1]['type'] = 'VEC3'; self.j['bufferViews'][self.j['accessors'][-1]['bufferView']]['byteStride'] = 4; self.ext.add('KHR_mesh_quantization'); self.need = {'KHR_mesh_quantization'}
            elif p.get('nrm') is not None: at['NORMAL'] = self.acc(p['nrm'], FLOAT, target=34962)
            if p.get('col') is not None:
                c = np.clip(np.asarray(p['col'], np.float64), 0, 1)
                if p.get('col16'): at['COLOR_0'] = self.acc((c * 65535 + 0.5).astype(np.uint16), U16, True, 34962)
                else:
                    if c.shape[1] == 3: c = np.hstack([c, np.ones((len(c), 1))])
                    at['COLOR_0'] = self.acc((c * 255 + 0.5).astype(np.uint8), U8, True, 34962)
            if p.get('uv') is not None: at['TEXCOORD_0'] = self.acc(np.round(np.asarray(p['uv']) * 65535), U16, True, 34962) if p.get('klein') else self.acc(p['uv'], FLOAT, target=34962)
            if p.get('joints') is not None:
                w = np.asarray(p['weights'], np.float64); q = np.floor(w * 255 + 1e-9).astype(int); q[np.arange(len(q)), np.argmax(w, 1)] += 255 - q.sum(1)   # als Bytes, Summe genau 255
                J = np.where(q > 0, np.asarray(p['joints']), 0)
                at['JOINTS_0'] = self.acc(J, U16 if J.max() > 255 else U8, target=34962)
                at['WEIGHTS_0'] = self.acc(q.astype(np.uint8), U8, True, 34962)
            pr = {'attributes': at}
            if p.get('idx') is not None:
                idx = np.asarray(p['idx']).ravel()
                pr['indices'] = self.acc(idx, U32 if idx.max() > 65535 else U16, target=34963)
            if p.get('mat') is not None: pr['material'] = p['mat']
            if p.get('targets'):
                pr['targets'] = []
                for dpos, dnrm in p['targets']:
                    t = {'POSITION': self.acc(dpos, FLOAT, target=34962, minmax=True)}
                    if dnrm is not None: t['NORMAL'] = self.acc(dnrm, FLOAT, target=34962)
                    pr['targets'].append(t)
            out.append(pr)
        m = {'primitives': out}
        if name: m['name'] = name
        if any(p.get('targets') for p in prims):
            m['weights'] = [0.0] * len(prims[0]['targets'])
        self.j['meshes'].append(m)
        return len(self.j['meshes']) - 1

    # ------------------------------------------------------------------ Knoten
    def node(self, name=None, mesh=None, t=None, r=None, s=None, children=None, skin=None, extras=None, root=False):
        n = {}
        if name: n['name'] = name
        if mesh is not None: n['mesh'] = mesh
        if skin is not None: n['skin'] = skin
        if t is not None and any(abs(x) > 1e-9 for x in t): n['translation'] = [float(x) for x in t]
        if r is not None and (abs(r[3] - 1) > 1e-9 or any(abs(x) > 1e-9 for x in r[:3])): n['rotation'] = [float(x) for x in r]
        if s is not None and any(abs(x - 1) > 1e-9 for x in s): n['scale'] = [float(x) for x in s]
        if children: n['children'] = list(children)
        if extras: n['extras'] = extras
        self.j['nodes'].append(n)
        i = len(self.j['nodes']) - 1
        if root: self.j['scenes'][0]['nodes'].append(i)
        return i

    def add_child(self, parent, child):
        self.j['nodes'][parent].setdefault('children', []).append(child)

    def skin(self, joints, ibms, skeleton=None, name=None):
        sk = {'joints': list(joints), 'inverseBindMatrices': self.acc(np.asarray(ibms, np.float32).reshape(-1, 16), FLOAT)}
        if skeleton is not None: sk['skeleton'] = skeleton
        if name: sk['name'] = name
        self.j.setdefault('skins', []).append(sk)
        return len(self.j['skins']) - 1

    def animation(self, name, channels):
        """channels: Liste (node, path, times, values[, interp]); path in translation|rotation|scale|weights"""
        samplers, chans, tcache = [], [], {}
        for ch in channels:
            node, path, times, vals = ch[:4]
            interp = ch[4] if len(ch) > 4 else 'LINEAR'
            times = np.asarray(times, np.float32)
            key = (times.tobytes(),)
            if key not in tcache: tcache[key] = self.acc(times, FLOAT, minmax=True)
            v = np.asarray(vals, np.float32)
            if path == 'weights': v = v.reshape(-1)
            si = len(samplers)
            if path == 'rotation': out_ = self.acc(np.round(np.clip(v, -1, 1) * 32767).astype(np.int16), 5122, True)   # 16-Bit-Quaternionen: halbe Größe
            else: out_ = self.acc(v if v.ndim > 1 or path == 'weights' else v.reshape(-1, 1), FLOAT)
            s = {'input': tcache[key], 'output': out_}
            if interp != 'LINEAR': s['interpolation'] = interp
            samplers.append(s)
            chans.append({'sampler': si, 'target': {'node': node, 'path': path}})
        self.j.setdefault('animations', []).append({'name': name, 'samplers': samplers, 'channels': chans})

    # ------------------------------------------------------------------ Ausgabe
    def bytes(self):
        j = dict(self.j)
        if self.ext: j['extensionsUsed'] = sorted(self.ext)
        if getattr(self, 'need', None): j['extensionsRequired'] = sorted(self.need)
        for k in ['materials', 'meshes', 'accessors', 'bufferViews']:
            if not j.get(k): j.pop(k, None)
        while len(self.bin) % 4: self.bin += b'\0'
        j['buffers'] = [{'byteLength': len(self.bin)}]
        js = json.dumps(j, separators=(',', ':')).encode()
        while len(js) % 4: js += b' '
        out = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(self.bin))
        out += struct.pack('<II', len(js), 0x4E4F534A) + js
        out += struct.pack('<II', len(self.bin), 0x004E4942) + bytes(self.bin)
        return out

    def save(self, path):
        b = self.bytes()
        with open(path, 'wb') as f: f.write(b)
        return len(b)


# ---------------------------------------------------------------------- Quaternionen
def quat_axis(axis, ang):
    a = np.asarray(axis, float); a = a / (np.linalg.norm(a) or 1)
    s = np.sin(ang / 2)
    return np.array([a[0] * s, a[1] * s, a[2] * s, np.cos(ang / 2)])


def quat_euler(rx=0, ry=0, rz=0):
    """Gradangaben, Reihenfolge X dann Y dann Z (intrinsisch wie three.js 'XYZ')."""
    qx = quat_axis((1, 0, 0), np.radians(rx)); qy = quat_axis((0, 1, 0), np.radians(ry)); qz = quat_axis((0, 0, 1), np.radians(rz))
    return qmul(qmul(qx, qy), qz)


def qmul(a, b):
    x1, y1, z1, w1 = a; x2, y2, z2, w2 = b
    return np.array([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
                     w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2])


def quat_to_mat(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def qfix(qs):
    """Vorzeichen aufeinanderfolgender Quaternionen angleichen (kürzester Weg beim Interpolieren)."""
    qs = np.array(qs, float)
    for i in range(1, len(qs)):
        if np.dot(qs[i], qs[i - 1]) < 0: qs[i] = -qs[i]
    return qs

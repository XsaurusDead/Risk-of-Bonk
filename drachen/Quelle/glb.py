"""GLB schreiben: mehrere Haut-Netze mit einem Skelett, Bilder als WebP, Bewegungen."""
import io, json, struct
import numpy as np
from PIL import Image
CT = {np.dtype('f4'): 5126, np.dtype('u1'): 5121, np.dtype('u2'): 5123, np.dtype('u4'): 5125, np.dtype('i2'): 5122}; TY = {1: 'SCALAR', 2: 'VEC2', 3: 'VEC3', 4: 'VEC4', 16: 'MAT4'}


class Glb:
    def __init__(self): self.j = dict(asset=dict(version='2.0', generator='Drachenwerk'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], textures=[], images=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)], accessors=[], bufferViews=[], skins=[], animations=[], extensionsUsed=['EXT_texture_webp']); self.b = bytearray()
    def roh(self, d, ziel=None):
        while len(self.b) % 4: self.b.append(0)
        v = dict(buffer=0, byteOffset=len(self.b), byteLength=len(d)); self.b += d
        if ziel: v['target'] = ziel
        self.j['bufferViews'].append(v); return len(self.j['bufferViews']) - 1
    def feld(self, a, ziel=None, norm=False, mm=False):
        a = np.ascontiguousarray(a); c = a.shape[1] if a.ndim == 2 else 1; q = dict(bufferView=self.roh(a.tobytes(), ziel), componentType=CT[a.dtype], count=len(a), type=TY[c])
        if norm: q['normalized'] = True
        if mm: q['min'] = np.atleast_1d(a.min(0)).tolist(); q['max'] = np.atleast_1d(a.max(0)).tolist()
        self.j['accessors'].append(q); return len(self.j['accessors']) - 1
    def bild(self, im, guete=90, verlustfrei=False):
        im = np.asarray(im); im = Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)) if im.dtype != np.uint8 else Image.fromarray(im); o = io.BytesIO(); im.save(o, 'WEBP', quality=guete, method=6, lossless=verlustfrei); self.j['images'].append(dict(bufferView=self.roh(o.getvalue()), mimeType='image/webp')); self.j['textures'].append(dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=len(self.j['images']) - 1)))); return len(self.j['textures']) - 1
    def stoff(self, name, farbe, relief=None, glut=None, rau=.7, doppelt=False):
        m = dict(name=name, pbrMetallicRoughness=dict(baseColorTexture=dict(index=farbe), metallicFactor=0, roughnessFactor=rau))
        if relief is not None: m['normalTexture'] = dict(index=relief)
        if glut is not None: m['emissiveTexture'] = dict(index=glut); m['emissiveFactor'] = [1, 1, 1]
        if doppelt: m['doubleSided'] = True
        self.j['materials'].append(m); return len(self.j['materials']) - 1
    def netz(self, name, V, N, uv, T, stoff, J=None, W=None, C=None, extra=None):
        w = None
        if W is not None: w = np.floor(W * 255 + .5).astype(int); w[np.arange(len(w)), W.argmax(1)] += 255 - w.sum(1); w = w.astype(np.uint8)
        a = dict(POSITION=self.feld(V.astype('f4'), 34962, mm=True), NORMAL=self.feld(N.astype('f4'), 34962), TEXCOORD_0=self.feld(uv.astype('f4'), 34962))
        if C is not None: a['COLOR_0'] = self.feld(np.c_[np.clip(C, 0, 1), np.ones(len(C))].__mul__(255).round().astype(np.uint8), 34962, True)
        if w is not None: a['JOINTS_0'] = self.feld(J.astype(np.uint8), 34962); a['WEIGHTS_0'] = self.feld(w, 34962, True)
        for k, v in (extra or {}).items(): a[k] = self.feld(v.astype('f4'), 34962)
        self.j['meshes'].append(dict(name=name, primitives=[dict(attributes=a, indices=self.feld(T.astype('u4').ravel(), 34963), material=stoff)])); return len(self.j['meshes']) - 1
    def skelett(self, S):
        self.kn = []
        for i, (n, h, p) in enumerate(S.B): self.j['nodes'].append(dict(name=n, translation=(h - (S.H[S.P[i]] if S.P[i] >= 0 else 0)).tolist())); self.kn.append(len(self.j['nodes']) - 1)
        for i, p in enumerate(S.P):
            if p >= 0: self.j['nodes'][self.kn[p]].setdefault('children', []).append(self.kn[i])
        self.j['scenes'][0]['nodes'].append(self.kn[0]); M = np.tile(np.eye(4), (len(S.B), 1, 1)); M[:, :3, 3] = -S.H; self.j['skins'].append(dict(joints=self.kn, skeleton=self.kn[0], inverseBindMatrices=self.feld(M.transpose(0, 2, 1).reshape(-1, 16).astype('f4')))); self.S = S
    def haut(self, name, netz): self.j['nodes'].append(dict(name=name, mesh=netz, skin=0)); self.j['scenes'][0]['nodes'].append(len(self.j['nodes']) - 1)
    def bewegung(self, name, zeiten, dreh, lage, mass):
        """dreh/lage/mass: {Knochen: (n, 4|3)}; Bahnen dürfen eigene Zeiten haben: (Zeiten, Werte)."""
        A = dict(name=name, channels=[], samplers=[]); tz = {}
        def zeit(t):
            k = np.asarray(t, 'f4').tobytes()
            if k not in tz: tz[k] = self.feld(np.asarray(t, 'f4'), mm=True)
            return tz[k]
        for d, pf in ((dreh, 'rotation'), (lage, 'translation'), (mass, 'scale')):
            for n, v in d.items():
                t, v = v if isinstance(v, tuple) else (zeiten, v); o = self.feld((np.clip(v, -1, 1) * 32767).round().astype('i2'), norm=True) if pf == 'rotation' else self.feld(np.asarray(v, 'f4')); A['samplers'].append(dict(input=zeit(t), output=o, interpolation='LINEAR')); A['channels'].append(dict(sampler=len(A['samplers']) - 1, target=dict(node=self.kn[self.S.I[n]], path=pf)))
        self.j['animations'].append(A)
    def schreiben(self, pfad):
        for k in ('skins', 'animations', 'materials', 'textures', 'images'):
            if not self.j[k]: del self.j[k]
        while len(self.b) % 4: self.b.append(0)
        self.j['buffers'] = [dict(byteLength=len(self.b))]; J = json.dumps(self.j, separators=(',', ':')).encode(); J += b' ' * (-len(J) % 4); open(pfad, 'wb').write(struct.pack('<4sII', b'glTF', 2, 12 + 8 + len(J) + 8 + len(self.b)) + struct.pack('<II', len(J), 0x4E4F534A) + J + struct.pack('<II', len(self.b), 0x004E4942) + self.b); return 28 + len(J) + len(self.b)

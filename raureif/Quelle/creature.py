"""Kreaturen im Format der WizardVR-Gegner: ein Mesh mit Skelett, Material 'Runes' mit Palettentextur (256 × 16)
und Leuchttextur, starre Gewichte je Fläche. Clips werden als Funktionen der Zeit beschrieben und abgetastet."""
import io
import numpy as np
from PIL import Image
from geo import M, hexrgb
from gltf import GLB, quat_euler, qmul, qfix

GLOW_MATS = ('rune', 'warm', 'aurora')


class Rig:
    def __init__(self, name):
        self.name = name; self.bones = []; self.idx = {}; self.mesh = M(); self.clips = []

    def bone(self, name, head, parent=None):
        self.idx[name] = len(self.bones)
        self.bones.append(dict(name=name, head=np.asarray(head, float), parent=None if parent is None else self.idx[parent]))
        return self.idx[name]

    def add(self, bone, *ms):
        for m in ms:
            if m is None: continue
            m = m.copy(); m.B[:] = self.idx[bone]; self.mesh = self.mesh + m
        return self

    def lift(self, dy):
        """Ganze Figur anheben (schwebende Gegner sollen mit dem tiefsten Punkt auf y = 0 stehen)."""
        for b in self.bones:
            if b['parent'] is None: continue
            b['head'] = b['head'] + [0, dy, 0]
        self.mesh.V = self.mesh.V + [0, dy, 0]
        return self

    def clip(self, name, dur, fn, fps=24, loop=True):
        """fn(u) mit u = t/dur in [0,1] liefert {bone: (rx, ry, rz)} in Grad und {'bone.t': (x, y, z)} als Versatz."""
        self.clips.append(dict(name=name, dur=dur, fn=fn, fps=fps, loop=loop)); return self

    # ------------------------------------------------------------------ Export
    def write(self, path):
        m = self.mesh.clean()
        # Palette: Flächenfarben quantisieren, Leuchtflächen markieren
        glow = np.isin(m.T, GLOW_MATS)
        cols = np.round(np.clip(m.C, 0, 1) * 255 / 3).astype(int) * 3
        keys = [tuple(c) + (int(g),) for c, g in zip(cols, glow)]
        uniq = sorted(set(keys), key=lambda k: (k[3], sum(k[:3])))
        step = 3
        while len(uniq) > 256:
            step += 3
            cols = np.round(np.clip(m.C, 0, 1) * 255 / step).astype(int) * step
            keys = [tuple(int(min(255, x)) for x in c) + (int(g),) for c, g in zip(cols, glow)]
            uniq = sorted(set(keys), key=lambda k: (k[3], sum(k[:3])))
        lut = {k: i for i, k in enumerate(uniq)}
        fidx = np.array([lut[k] for k in keys])
        base = Image.new('RGB', (256, 16)); emis = Image.new('RGB', (256, 16))
        for k, i in lut.items():
            c = tuple(int(min(255, x)) for x in k[:3]); base.putpixel((i, 0), c)
            if k[3]: emis.putpixel((i, 0), c)
        def png(im):
            b = io.BytesIO(); im.save(b, 'PNG'); return b.getvalue()
        g = GLB('WizardVR / Forge')
        t0 = g.png_texture(png(base)); t1 = g.png_texture(png(emis))
        mat = g.material('Runes', rough=0.84, base_tex=t0, emis_tex=t1)
        # Geometrie flach, je Fläche eine Farbe und ein Knochen
        P, N, _ = m.flat()
        uv = np.repeat(np.stack([(fidx + 0.5) / 256, np.full(len(fidx), 0.5 / 16)], 1), 3, axis=0)
        J = np.zeros((len(P), 4), np.uint16); J[:, 0] = np.repeat(m.B, 3)
        W = np.zeros((len(P), 4), np.float32); W[:, 0] = 1
        mesh = g.mesh(self.name, [{'pos': P, 'nrm': N, 'uv': uv, 'joints': J, 'weights': W, 'mat': mat}])
        # Knoten: Root und Knochen (Ruhepose ohne Drehung)
        nodes = []
        for i, b in enumerate(self.bones):
            ph = self.bones[b['parent']]['head'] if b['parent'] is not None else np.zeros(3)
            nodes.append(g.node(b['name'], t=b['head'] - ph))
        for i, b in enumerate(self.bones):
            if b['parent'] is not None: g.add_child(nodes[b['parent']], nodes[i])
        g.j['scenes'][0]['nodes'].append(nodes[0])
        ibm = []
        for b in self.bones:
            M4 = np.eye(4); M4[:3, 3] = -b['head']; ibm.append(M4.T.reshape(-1))  # spaltenweise
        sk = g.skin(nodes, ibm, skeleton=nodes[0])
        mn = g.node(self.name, mesh, skin=sk, root=True)
        # Clips
        for c in self.clips:
            n = max(2, int(round(c['dur'] * c['fps'])) + 1)
            times = np.linspace(0, c['dur'], n)
            samples = [c['fn'](t / c['dur']) for t in times]
            if c['loop']: samples[-1] = samples[0]
            chans = []
            for i, b in enumerate(self.bones):
                nm = b['name']
                if any(nm in s for s in samples):
                    qs = qfix([quat_euler(*s.get(nm, (0, 0, 0))) for s in samples])
                    chans.append((nodes[i], 'rotation', times, qs))
                if any(nm + '.t' in s for s in samples):
                    ph = self.bones[b['parent']]['head'] if b['parent'] is not None else np.zeros(3)
                    rest = b['head'] - ph
                    chans.append((nodes[i], 'translation', times, [rest + np.asarray(s.get(nm + '.t', (0, 0, 0))) for s in samples]))
                if any(nm + '.s' in s for s in samples):
                    chans.append((nodes[i], 'scale', times, [np.broadcast_to(np.asarray(s.get(nm + '.s', 1.0), float), 3) for s in samples]))
            g.animation(c['name'], chans)
        size = g.save(path)
        return size, len(uniq), m.ntris()


# ---------------------------------------------------------------------- Hilfen für Clips
def S(u, k=1):  # Sinus über einen Zyklus (k Zyklen je Clip)
    return np.sin(2 * np.pi * k * u)

def C(u, k=1):
    return np.cos(2 * np.pi * k * u)

def ease(x):
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)

def env(u, a, b, c=None, d=None):
    """Hüllkurve: steigt von a nach b auf 1, hält bis c, fällt bis d auf 0."""
    if c is None: return ease((u - a) / max(1e-6, b - a))
    return ease((u - a) / max(1e-6, b - a)) * (1 - ease((u - c) / max(1e-6, d - c)))

def keys(u, pts):
    """Stückweise weiche Interpolation: pts = [(u0, v0), (u1, v1), ...] mit v als Zahl oder Tupel."""
    pts = sorted(pts, key=lambda p: p[0])
    if u <= pts[0][0]: return np.asarray(pts[0][1], float)
    for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
        if u <= u1:
            t = ease((u - u0) / max(1e-6, u1 - u0)); return np.asarray(v0, float) * (1 - t) + np.asarray(v1, float) * t
    return np.asarray(pts[-1][1], float)

def mergepose(*ds):
    out = {}
    for d in ds:
        for k, v in d.items():
            out[k] = tuple(np.asarray(out.get(k, (0, 0, 0)), float) + np.asarray(v, float)) if not k.endswith('.s') else v
    return out

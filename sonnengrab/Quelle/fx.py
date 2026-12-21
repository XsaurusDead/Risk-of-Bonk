"""Angriffseffekte im RuneFX-Format (wie v2/assets/spells): je Phase ein Tor-Knoten 'gate_<phase>' mit Gelenken
'<phase>_<i>' und einem Skin-Mesh '<phase>'. Jedes Teilstück hängt starr an einem Gelenk, die Bewegung liegt in den Gelenken.
Materialien 'Core' (deckend, unbeleuchtet) und 'Glow' (additiv). Flug zeigt nach -Z, Flächen haben Radius 1, Strahlen gehen entlang +Y."""
import json
import numpy as np
from geo import M, lin, hexrgb
from gltf import GLB, quat_euler, qfix


class Piece:
    def __init__(self, mesh, glow=False, fn=None, alpha=1.0, fade=0.0):
        self.mesh, self.glow, self.fn, self.alpha, self.fade = mesh, glow, fn, alpha, fade


class Phase:
    def __init__(self, name, dur, loop):
        self.name, self.dur, self.loop, self.pieces = name, dur, loop, []

    def add(self, mesh, glow=False, fn=None, alpha=1.0, fade=0.0):
        self.pieces.append(Piece(mesh, glow, fn, alpha, fade)); return self

    def tris(self): return sum(p.mesh.ntris() for p in self.pieces)


class FX:
    def __init__(self, fid, name, user, kind, desc, accent='#86ecff'):
        self.id, self.name, self.user, self.kind, self.desc, self.accent = fid, name, user, kind, desc, accent
        self.phases = []

    def phase(self, name, dur, loop=None):
        p = Phase(name, dur, name in ('flight', 'area', 'beam') if loop is None else loop); self.phases.append(p); return p

    def write(self, glb_path, json_path, fps=30):
        g = GLB('RuneFX')
        core = g.material('Core', rough=1.0, double=True, unlit=True)
        glow = g.material('Glow', rough=1.0, double=True, unlit=True, blend=True)
        info = {}
        gates = {}
        for ph in self.phases:
            gate = g.node('gate_' + ph.name, s=(1, 1, 1))
            g.j['nodes'][gate]['scale'] = [0, 0, 0]
            joints = [gate]
            for i, pc in enumerate(ph.pieces):
                j = g.node(f'{ph.name}_{i}'); g.add_child(gate, j); joints.append(j)
            prims = []
            for mat, isglow in ((core, False), (glow, True)):
                P_, C_, J_ = [], [], []
                for i, pc in enumerate(ph.pieces):
                    if pc.glow != isglow or pc.mesh.ntris() == 0: continue
                    P, N, C = pc.mesh.clean().flat()
                    r = np.linalg.norm(P, axis=1); rmax = r.max() or 1
                    a = pc.alpha * (1 - pc.fade * r / rmax)
                    P_.append(P); C_.append(np.hstack([lin(C), a[:, None]])); J_.append(np.full(len(P), i + 1))
                if not P_: continue
                P = np.vstack(P_); C = np.vstack(C_); J = np.concatenate(J_)
                joints4 = np.zeros((len(P), 4), np.uint8); joints4[:, 0] = J
                W = np.zeros((len(P), 4), np.float32); W[:, 0] = 1
                prims.append({'pos': P, 'col': C, 'col16': True, 'joints': joints4, 'weights': W, 'mat': mat})
            sk = g.skin(joints, [np.eye(4).reshape(-1)] * len(joints), skeleton=gate)
            mesh = g.mesh(ph.name + '_mesh', prims)
            mn = g.node(ph.name, mesh, skin=sk)
            g.j['scenes'][0]['nodes'] += [gate, mn]
            gates[ph.name] = (gate, joints)
            info[ph.name] = {'duration': round(ph.dur, 3), 'loop': ph.loop, 'triangles': ph.tris()}
        for ph in self.phases:
            n = max(2, int(round(ph.dur * fps)) + 1)
            times = np.linspace(0, ph.dur, n)
            chans = []
            for other, (gate, _) in gates.items():
                chans.append((gate, 'scale', times, np.full((n, 3), 1.0 if other == ph.name else 0.0), 'STEP'))
            _, joints = gates[ph.name]
            for i, pc in enumerate(ph.pieces):
                fn = pc.fn or (lambda u: {})
                ss = [fn(t / ph.dur) for t in times]
                if ph.loop: ss[-1] = fn(1.0)
                chans.append((joints[i + 1], 'translation', times, [np.asarray(s.get('t', (0, 0, 0)), float) for s in ss]))
                chans.append((joints[i + 1], 'rotation', times, qfix([quat_euler(*s.get('r', (0, 0, 0))) for s in ss])))
                chans.append((joints[i + 1], 'scale', times, [np.broadcast_to(np.maximum(np.asarray(s.get('s', 1.0), float), 1e-4), 3) for s in ss]))
            g.animation(ph.name, chans)
        size = g.save(glb_path)
        meta = {'id': self.id, 'parts': [p.name for p in self.phases], 'frames': {}, 'fps': fps, 'additive': True, 'clips': info,
                'blend': {'Core': 'opaque', 'Glow': 'additive'}}
        json.dump(meta, open(json_path, 'w'), indent=2, ensure_ascii=False)
        return size, info


# ---------------------------------------------------------------------- Zeitfunktionen
def ease(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def out(x): x = np.clip(x, 0, 1); return 1 - (1 - x) ** 3
def pop(u, a, b, c, d):
    """0 bis a, wächst bis b auf 1, hält bis c, schrumpft bis d."""
    return ease((u - a) / max(1e-6, b - a)) * (1 - ease((u - c) / max(1e-6, d - c)))

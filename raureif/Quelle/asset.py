"""Umgebungs-Modelle: statischer Teil, bewegliche Teile mit Drehpunkt und Wellen per Morph-Ziel.
Ausgabe als Einzel-GLB mit Clip 'Idle' und als Baustein im gemeinsamen Kit."""
import numpy as np
from geo import M, lin
from gltf import GLB, quat_axis, qmul, qfix

PFX = 'RF_'
MATS = {
    'solid': dict(name=PFX + 'Fels', rough=0.88),
    'ice':   dict(name=PFX + 'Eis', rough=0.3, emissive=(0.035, 0.085, 0.13)),
    'snow':  dict(name=PFX + 'Schnee', rough=0.95),
    'rune':  dict(name=PFX + 'Runen', rough=0.5, emissive=(0.2, 0.62, 0.9)),
    'warm':  dict(name=PFX + 'Flamme', rough=0.5, emissive=(1.0, 0.6, 0.2)),
    'aurora': dict(name=PFX + 'Polar', rough=0.5, emissive=(0.62, 0.34, 1.0)),
    'gold':  dict(name=PFX + 'Gold', rough=0.45, metal=0.0, emissive=(0.12, 0.08, 0.02)),
}
MAT_ORDER = list(MATS)


def mat_index(g, used, cache):
    for k in used:
        if k not in cache:
            d = MATS[k]
            cache[k] = g.material(d['name'], emissive=d.get('emissive', (0, 0, 0)), rough=d['rough'], metal=d.get('metal', 0.0))
    return cache


def prims_of(m: M, cache, origin=(0, 0, 0)):
    out = []
    for k in MAT_ORDER:
        sel = m.T == k
        if not sel.any(): continue
        sub = M(); sub.V = m.V - origin; sub.F = m.F[sel]; sub.C = m.C[sel]; sub.T = m.T[sel]; sub.B = m.B[sel]
        sub = sub.clean()
        if not sub.ntris(): continue
        P, N, C = sub.flat()
        out.append({'pos': P, 'nrm': N, 'col': lin(C), 'mat': cache[k], '_m': sub})
    return out


# ---------------------------------------------------------------------- Bewegungen (t in Sekunden, d = Dauer)
def spin(axis=(0, 1, 0), rev=1):
    return lambda t, d: {'r': quat_axis(axis, 2 * np.pi * rev * t / d)}

def swing(axis=(0, 0, 1), amp=8, cyc=2, ph=0.0, base=0.0):
    return lambda t, d: {'r': quat_axis(axis, np.radians(base + amp * np.sin(2 * np.pi * cyc * t / d + ph)))}

def bob(amp=0.08, cyc=2, ph=0.0, axis=(0, 1, 0)):
    return lambda t, d: {'t': np.asarray(axis) * amp * np.sin(2 * np.pi * cyc * t / d + ph)}

def pulse(amp=0.08, cyc=4, ph=0.0, base=1.0):
    return lambda t, d: {'s': np.full(3, base + amp * np.sin(2 * np.pi * cyc * t / d + ph))}

def flicker(amp=0.18, cycs=(7, 11, 17), ph=0.0, axis_scale=(0.6, 1.0, 0.6)):
    def f(t, d):
        v = sum(np.sin(2 * np.pi * c * t / d + ph * (i + 1)) / (i + 1) for i, c in enumerate(cycs)) / 1.8
        s = 1 + amp * v * np.asarray(axis_scale)
        return {'s': s}
    return f

def combo(*fs):
    def f(t, d):
        out = {'t': np.zeros(3), 'r': np.array([0, 0, 0, 1.0]), 's': np.ones(3)}
        for g in fs:
            o = g(t, d)
            if 't' in o: out['t'] = out['t'] + o['t']
            if 'r' in o: out['r'] = qmul(out['r'], o['r'])
            if 's' in o: out['s'] = out['s'] * o['s']
        return out
    return f


class Asset:
    def __init__(self, name, de, group, note='', dur=8.0):
        self.name, self.de, self.group, self.note, self.dur = name, de, group, note, dur
        self.static = M(); self.parts = []; self.waves = []

    def add(self, *ms):
        for m in ms:
            if m is not None: self.static = self.static + m
        return self

    def part(self, m, pivot=(0, 0, 0), fn=None, kind='', extras=None):
        """Bewegliches Teil. m in Modellkoordinaten, pivot = Drehpunkt."""
        self.parts.append(dict(m=m, pivot=np.asarray(pivot, float), fn=fn, kind=kind, extras=extras or {}))
        return self

    def wave(self, m, t1, t2, cyc=2, kind='wave'):
        """Morph-Welle: t1, t2 = Versatzfunktionen V->dV. Gewichte cos/-sin ergeben eine laufende Welle."""
        self.waves.append(dict(m=m, t1=t1, t2=t2, cyc=cyc, kind=kind)); return self

    @property
    def animated(self): return any(p['fn'] for p in self.parts) or bool(self.waves)

    def all_mesh(self):
        m = self.static
        for p in self.parts: m = m + p['m']
        for w in self.waves: m = m + w['m']
        return m

    def tris(self): return self.all_mesh().ntris()

    # ------------------------------------------------------------------ Einzel-GLB
    def write(self, path, keys=None):
        g = GLB(); cache = {}
        allm = self.all_mesh(); mat_index(g, [k for k in MAT_ORDER if (allm.T == k).any()], cache)
        kids = []
        if self.static.ntris():
            kids.append(g.node(self.name + '_Fest', g.mesh(self.name + '_Fest', [{k: v for k, v in p.items() if k != '_m'} for p in prims_of(self.static, cache)])))
        chans = []
        n = keys or max(25, int(self.dur * 6) + 1)
        times = np.linspace(0, self.dur, n)
        for i, p in enumerate(self.parts):
            mi = g.mesh(f'{self.name}_Teil{i}', [{k: v for k, v in q.items() if k != '_m'} for q in prims_of(p['m'], cache, p['pivot'])])
            inner = g.node(f'{self.name}_Teil{i}_Mesh', mi)
            piv = g.node(f'{self.name}_Teil{i}', None, t=p['pivot'], children=[inner], extras=({'bewegung': p['kind'], **p['extras']} if p['kind'] else None))
            kids.append(piv)
            if p['fn']:
                ss = [p['fn'](t, self.dur) for t in times]
                if any('r' in s for s in ss): chans.append((piv, 'rotation', times, qfix([s.get('r', [0, 0, 0, 1]) for s in ss])))
                if any('t' in s for s in ss): chans.append((piv, 'translation', times, [p['pivot'] + s.get('t', 0) for s in ss]))
                if any('s' in s for s in ss): chans.append((piv, 'scale', times, [s.get('s', np.ones(3)) for s in ss]))
        for i, w in enumerate(self.waves):
            pr = []
            for q in prims_of(w['m'], cache):
                sub = q.pop('_m'); P0 = sub.V[sub.F].reshape(-1, 3)
                d1 = w['t1'](P0); d2 = w['t2'](P0)
                q['targets'] = [(d1, None), (d2, None)]; pr.append(q)
            node = g.node(f'{self.name}_Welle{i}', g.mesh(f'{self.name}_Welle{i}', pr), extras={'bewegung': w['kind']})
            kids.append(node)
            ph = 2 * np.pi * w['cyc'] * times / self.dur
            chans.append((node, 'weights', times, np.stack([np.cos(ph), -np.sin(ph)], 1)))
        g.node(self.name, None, children=kids, root=True)
        if chans: g.animation('Idle', chans)
        return g.save(path)

    # ------------------------------------------------------------------ Baustein im Kit (Grundpose, ohne Clip)
    def kit_nodes(self, g, cache):
        allm = self.all_mesh(); mat_index(g, [k for k in MAT_ORDER if (allm.T == k).any()], cache)
        kids = []
        if self.static.ntris():
            kids.append(g.node(None, g.mesh(None, [{k: v for k, v in p.items() if k != '_m'} for p in prims_of(self.static, cache)])))
        for i, p in enumerate(self.parts):
            ex = {'bewegung': p['kind'], 'drehpunkt': [round(float(x), 4) for x in p['pivot']], **p['extras']} if p['kind'] else None
            kids.append(g.node(f'{self.name}_Teil{i}', g.mesh(None, [{k: v for k, v in q.items() if k != '_m'} for q in prims_of(p['m'], cache)]), extras=ex))
        for i, w in enumerate(self.waves):
            kids.append(g.node(f'{self.name}_Welle{i}', g.mesh(None, [{k: v for k, v in q.items() if k != '_m'} for q in prims_of(w['m'], cache)]), extras={'bewegung': w['kind']}))
        return g.node(self.name, None, children=kids, root=True)

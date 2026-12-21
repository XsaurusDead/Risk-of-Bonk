"""Umgebungs-Modelle für Sonnengrab. Jedes bewegte Teil hat eine parametrische Bewegung (Motion), aus der
sowohl der glTF-Clip 'Idle' der Einzeldatei als auch die Shader-Daten im Kit (extras.bewegung, extras.drehpunkt,
extras.mov) entstehen. extras.mov folgt der MOV-Tabelle aus v2/js/rfmove.js:
[Drehung rad/s, Achse x, y, z, Schwingen rad, Schwingen Hz, Heben m, Heben Hz, Skala min, Skala max, Höhe/Breite, Skala Hz, Gleiten m]."""
import numpy as np
from geo import M, lin
from gltf import GLB, quat_axis, qmul, qfix

PFX = 'SG_'
DUR = 12.0  # Länge jedes Idle-Clips; alle Frequenzen sind Vielfache von 1/12 Hz, damit der Clip nahtlos läuft
MATS = {
    'solid': dict(name=PFX + 'Stein', rough=0.9),
    'sand':  dict(name=PFX + 'Sand', rough=1.0),
    'gold':  dict(name=PFX + 'Gold', rough=0.45, emissive=(0.14, 0.09, 0.02)),
    'lapis': dict(name=PFX + 'Lapis', rough=0.5, emissive=(0.02, 0.04, 0.1)),
    'warm':  dict(name=PFX + 'Flamme', rough=0.5, emissive=(1.0, 0.55, 0.16)),
    'magic': dict(name=PFX + 'Skarabaeus', rough=0.5, emissive=(0.12, 0.85, 0.72)),
    'sun':   dict(name=PFX + 'Sonne', rough=0.5, emissive=(1.0, 0.78, 0.3)),
    'water': dict(name=PFX + 'Wasser', rough=0.2, emissive=(0.04, 0.22, 0.26)),
    'hell':  dict(name=PFX + 'Hoellenglut', rough=0.5, emissive=(1.0, 0.14, 0.05)),
    'beam':  dict(name=PFX + 'Lichtstrahl', rough=1.0, emissive=(0.55, 0.42, 0.2), alpha=0.16),
}
MAT_ORDER = list(MATS)
TAU = 2 * np.pi


def hz(cycles):
    """Frequenz für eine ganze Zahl Zyklen je Clip."""
    return cycles / DUR


class Motion:
    """Bewegung eines Teils, deckungsgleich mit dem Shader in rfmove.js.
    kind: starr | flackern | wind | fahne | dampf | funken | fontaene | tropfen | schimmern | blaettern"""
    def __init__(self, kind='starr', spin=0, axis=(0, 1, 0), osc=0, osc_c=0, bob=0, bob_c=0, smin=1, smax=1, sy=1, s_c=0, slide=0, ph=0.0):
        self.kind, self.axis = kind, np.asarray(axis, float) / (np.linalg.norm(axis) or 1)
        self.spin = spin * TAU / DUR          # spin = ganze Umdrehungen je Clip
        self.osc, self.of = np.radians(osc), hz(osc_c)
        self.bob, self.bf = bob, hz(bob_c)
        self.smin, self.smax, self.sy, self.sf = smin, smax, sy, hz(s_c)
        self.slide, self.ph = slide, ph

    def mov(self):
        r = lambda v: round(float(v), 4)
        return [r(self.spin), r(self.axis[0]), r(self.axis[1]), r(self.axis[2]), r(self.osc), r(self.of), r(self.bob), r(self.bf),
                r(self.smin), r(self.smax), r(self.sy), r(self.sf), r(self.slide)]

    def __call__(self, t, d):
        """Transform zur Zeit t für den glTF-Clip (Näherung des Shaders für Einzeldateien)."""
        k = self.kind; p = self.ph * TAU
        if k in ('dampf', 'funken'):
            f = (t * self.bf + self.ph) % 1.0
            s = (self.smax * np.sin(np.pi * f) ** 0.7) if self.smax > 1.2 else (1 - f * 0.92) * min(1, f / 0.08)
            return {'t': np.array([0.06 * np.sin(t * 1.7 + p), f * self.bob * 2, 0]), 's': np.full(3, max(0.01, s))}
        if k == 'tropfen':
            f = (t * self.bf + self.ph) % 1.0
            return {'t': np.array([0, -self.bob * 2 * f, 0]), 's': np.full(3, max(0.01, 1 - (1 - self.smin) * f))}
        if k == 'fontaene':
            f = (t / DUR + self.ph) % 1.0
            s = min(1, f / 0.07) * (1 - np.clip((f - 0.32) / 0.18, 0, 1))
            s = max(0.02, s * self.smax)
            return {'s': np.array([s, max(0.02, s * self.sy), s])}
        if k == 'schimmern':
            f = (t * self.bf + self.ph) % 1.0
            return {'t': np.array([1, 0, 0]) * (f * 2 - 1) * self.slide}
        ang = self.spin * t + (self.osc * (1 - np.cos(TAU * self.of * t)) if k == 'blaettern' else self.osc * np.sin(TAU * self.of * t + p))
        sa = (self.smax - self.smin) / 2
        pul = (np.sin(TAU * self.sf * t + p) * 0.62 + np.sin(TAU * self.sf * 2 * t + 1.3 + p) * 0.38) if k == 'flackern' else np.sin(TAU * self.sf * t + p)
        s = 1 + sa * pul
        out = {'r': quat_axis(self.axis, ang), 's': np.array([s, 1 + (s - 1) * self.sy, s]), 't': np.array([0, self.bob * np.sin(TAU * self.bf * t + p), 0])}
        return out


# Kurzformen
def spin(rev=1, axis=(0, 1, 0), **kw): return Motion('starr', spin=rev, axis=axis, **kw)
def swing(deg=6, cyc=2, axis=(0, 0, 1), **kw): return Motion('starr', osc=deg, osc_c=cyc, axis=axis, **kw)
def bob(h=0.08, cyc=2, **kw): return Motion('starr', bob=h, bob_c=cyc, **kw)
def pulse(a=0.06, cyc=3, sy=1.0, **kw): return Motion('starr', smin=1 - a, smax=1 + a, s_c=cyc, sy=sy, **kw)
def flame(a=0.14, cyc=24, **kw): return Motion('flackern', smin=1 - a, smax=1 + a, s_c=cyc, sy=1.6, **kw)
def steam(rise=0.8, cyc=6, grow=1.6, **kw): return Motion('dampf', bob=rise / 2, bob_c=cyc, smax=grow, **kw)
def sparks(rise=0.8, cyc=8, **kw): return Motion('funken', bob=rise / 2, bob_c=cyc, smax=1.0, **kw)
def drip(fall=1.0, cyc=6, shrink=0.6, **kw): return Motion('tropfen', bob=fall / 2, bob_c=cyc, smin=shrink, **kw)
def fountain(h=1.0, sy=1.0, **kw): return Motion('fontaene', smax=h, sy=sy, **kw)
def shimmer(w=0.6, **kw): return Motion('schimmern', slide=w, bob_c=2, axis=(1, 0, 0), **kw)
def wind(**kw): return Motion('wind', **kw)
def flag(**kw): return Motion('fahne', **kw)


def mat_index(g, used, cache):
    for k in used:
        if k not in cache:
            d = MATS[k]
            al = d.get('alpha')
            cache[k] = g.material(d['name'], color=(1, 1, 1, al) if al else (1, 1, 1, 1), emissive=d.get('emissive', (0, 0, 0)), rough=d['rough'], metal=d.get('metal', 0.0), blend=bool(al), double=bool(al))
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


class Asset:
    def __init__(self, name, de, group, note=''):
        self.name, self.de, self.group, self.note = name, de, group, note
        self.static = M(); self.parts = []; self.waves = []

    def add(self, *ms):
        for m in ms:
            if m is not None: self.static = self.static + m
        return self

    def part(self, m, pivot=(0, 0, 0), motion=None):
        """Bewegliches Teil in Modellkoordinaten; pivot = Drehpunkt; motion = Motion."""
        self.parts.append(dict(m=m, pivot=np.asarray(pivot, float), mo=motion)); return self

    def wave(self, m, t1, t2, cyc=2, kind='fahne'):
        """Morph-Welle für die Einzeldatei; im Kit trägt das Teil extras.bewegung = kind (fahne oder wind)."""
        self.waves.append(dict(m=m, t1=t1, t2=t2, cyc=cyc, kind=kind)); return self

    @property
    def animated(self): return any(p['mo'] for p in self.parts) or bool(self.waves)

    def all_mesh(self):
        m = self.static
        for p in self.parts: m = m + p['m']
        for w in self.waves: m = m + w['m']
        return m

    def tris(self): return self.all_mesh().ntris()

    def moves(self):
        return sorted({p['mo'].kind for p in self.parts if p['mo']} | {w['kind'] for w in self.waves})

    def write(self, path):
        g = GLB('Sonnengrab / Runenwaechter'); cache = {}
        allm = self.all_mesh(); mat_index(g, [k for k in MAT_ORDER if (allm.T == k).any()], cache)
        kids, chans = [], []
        if self.static.ntris():
            kids.append(g.node(self.name + '_Fest', g.mesh(self.name + '_Fest', [{k: v for k, v in p.items() if k != '_m'} for p in prims_of(self.static, cache)])))
        times = np.linspace(0, DUR, int(DUR * 8) + 1)
        for i, p in enumerate(self.parts):
            mi = g.mesh(f'{self.name}_Teil{i}', [{k: v for k, v in q.items() if k != '_m'} for q in prims_of(p['m'], cache, p['pivot'])])
            inner = g.node(f'{self.name}_Teil{i}_Mesh', mi)
            mo = p['mo']
            ex = {'bewegung': mo.kind, 'drehpunkt': [round(float(x), 4) for x in p['pivot']], 'mov': mo.mov()} if mo else None
            piv = g.node(f'{self.name}_Teil{i}', None, t=p['pivot'], children=[inner], extras=ex)
            kids.append(piv)
            if mo:
                ss = [mo(t, DUR) for t in times]; ss[-1] = ss[0] if mo.kind not in ('dampf', 'funken', 'tropfen', 'schimmern', 'fontaene') else ss[-1]
                if any('r' in s for s in ss): chans.append((piv, 'rotation', times, qfix([s.get('r', [0, 0, 0, 1]) for s in ss])))
                chans.append((piv, 'translation', times, [p['pivot'] + s.get('t', 0) for s in ss]))
                if any('s' in s for s in ss): chans.append((piv, 'scale', times, [s.get('s', np.ones(3)) for s in ss]))
        for i, w in enumerate(self.waves):
            pr = []
            for q in prims_of(w['m'], cache):
                sub = q.pop('_m'); P0 = sub.V[sub.F].reshape(-1, 3)
                q['targets'] = [(w['t1'](P0), None), (w['t2'](P0), None)]; pr.append(q)
            node = g.node(f'{self.name}_Welle{i}', g.mesh(f'{self.name}_Welle{i}', pr), extras={'bewegung': w['kind']})
            kids.append(node)
            ph = TAU * w['cyc'] * times / DUR
            chans.append((node, 'weights', times, np.stack([np.cos(ph), -np.sin(ph)], 1)))
        g.node(self.name, None, children=kids, root=True)
        if chans: g.animation('Idle', chans)
        return g.save(path)

    def kit_nodes(self, g, cache):
        allm = self.all_mesh(); mat_index(g, [k for k in MAT_ORDER if (allm.T == k).any()], cache)
        kids = []
        if self.static.ntris():
            kids.append(g.node(None, g.mesh(None, [{k: v for k, v in p.items() if k != '_m'} for p in prims_of(self.static, cache)])))
        for i, p in enumerate(self.parts):
            mo = p['mo']
            ex = {'bewegung': mo.kind, 'drehpunkt': [round(float(x), 4) for x in p['pivot']], 'mov': mo.mov()} if mo else None
            kids.append(g.node(f'{self.name}_Teil{i}', g.mesh(None, [{k: v for k, v in q.items() if k != '_m'} for q in prims_of(p['m'], cache)]), extras=ex))
        for i, w in enumerate(self.waves):
            kids.append(g.node(f'{self.name}_Welle{i}', g.mesh(None, [{k: v for k, v in q.items() if k != '_m'} for q in prims_of(w['m'], cache)]), extras={'bewegung': w['kind']}))
        return g.node(self.name, None, children=kids, root=True)

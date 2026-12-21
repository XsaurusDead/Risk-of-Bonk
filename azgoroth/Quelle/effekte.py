"""Angriffseffekte von Azgoroth im RuneFX-Format (gate_<phase>, Gelenke <phase>_<i>, Materialien Core und Glow),
fein aufgelöst mit weichen Farb- und Deckkraftverläufen je Ecke. Flug und Kegel zeigen nach -Z, Flächen haben Radius 1."""
import json
import numpy as np
from gltf import GLB, quat_euler, qfix
from sdf import vnormals, worley

hexc = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255
ease = lambda x: (lambda c: c * c * (3 - 2 * c))(np.clip(x, 0, 1))
out = lambda x: 1 - (1 - np.clip(x, 0, 1)) ** 3
pop = lambda u, a, b, c, d: ease((u - a) / max(1e-6, b - a)) * (1 - ease((u - c) / max(1e-6, d - c)))
FIRE = [(0, '#ffe9a8'), (0.16, '#ffc04a'), (0.42, '#ff7a1c'), (0.72, '#f03a0a'), (1, '#8a1204')]
LAVA = [(0, '#fff0b0'), (0.35, '#ffb030'), (0.7, '#ff5a10'), (1, '#a01a04')]


def ramp(t, st):
    x = [s[0] for s in st]; c = np.array([hexc(s[1]) for s in st]); return np.stack([np.interp(t, x, c[:, k]) for k in range(3)], 1)


class Netz:
    def __init__(self, V, F, C, A=1.0):
        self.V = np.asarray(V, float); self.F = np.asarray(F, np.int64); n = len(self.V); self.C = np.broadcast_to(np.asarray(C, float), (n, 3)).copy(); self.A = np.broadcast_to(np.asarray(A, float), (n,)).copy()

    def __add__(self, o): return Netz(np.vstack([self.V, o.V]), np.vstack([self.F, o.F + len(self.V)]), np.vstack([self.C, o.C]), np.r_[self.A, o.A])
    def t(self, *d): return Netz(self.V + np.array(d, float), self.F, self.C, self.A)
    def s(self, *k): return Netz(self.V * np.array(k, float), self.F, self.C, self.A)

    def r(self, x=0, y=0, z=0):
        from sdf import rot
        return Netz(self.V @ rot(x, y, z).T, self.F, self.C, self.A)


def total(ms):
    m = ms[0]
    for o in ms[1:]: m = m + o
    return m


def gridF(nu, nv, wrap=False):
    F = []
    for i in range(nu - 1):
        for j in range(nv if wrap else nv - 1): a, b = i * nv + j, i * nv + (j + 1) % nv; F += [(a, b, b + nv), (a, b + nv, a + nv)]
    return np.array(F)


def scheibe(r=1.0, st=FIRE, n=32, rings=7, a=0.8, power=1.6, noise=0.25, seed=1, r0=0.0):
    """Weiche Scheibe in der XY-Ebene: Mitte hell, Rand läuft unregelmäßig aus."""
    rng = np.random.default_rng(seed); ph = np.linspace(0, 2 * np.pi, n, endpoint=False); w = 1 + noise * sum(rng.uniform(0.2, 0.5) * np.sin(k * ph + rng.uniform(0, 6)) for k in (2, 3, 5, 7)); rr = np.linspace(r0, 1, rings)
    V = np.array([[r * q * np.cos(p) * (1 + (x - 1) * q), r * q * np.sin(p) * (1 + (x - 1) * q), 0] for q in rr for p, x in zip(ph, w)]); t = np.repeat((rr - r0) / (1 - r0), n)
    return Netz(V, gridF(rings, n, True), ramp(t, st), a * (1 - t) ** power if r0 == 0 else a * np.sin(np.pi * t) ** power)


def puff(r=1.0, st=FIRE, a=0.5, seed=1, n=24, rings=6): return scheibe(r, st, n, rings, a, seed=seed) + scheibe(r, st, n, rings, a, seed=seed + 1).r(0, 90, 0) + scheibe(r, st, n, rings, a, seed=seed + 2).r(90, 0, 0)


def zunge(L=1.0, w=0.2, st=FIRE, a=0.55, seed=1, nu=18, nv=7, sheets=3, bend=0.18):
    """Flammenzunge entlang +Y aus gekreuzten, geschwungenen Blättern; Ränder und Spitze laufen aus."""
    rng = np.random.default_rng(seed); u = np.linspace(0, 1, nu); v = np.linspace(-1, 1, nv); p1, p2 = rng.uniform(0, 6, 2); ms = []
    cx = bend * L * u ** 1.4 * np.sin(4.5 * u + p1); cz = bend * L * u ** 1.4 * np.sin(5 * u + p2); wid = w * np.sin(np.pi * np.clip(0.12 + 0.88 * u, 0, 1)) ** 0.7 * (1 - 0.55 * u) * (1 + 0.25 * np.sin(9 * u + p1))
    for k in range(sheets):
        an = np.pi * k / sheets; V = np.array([[cx[i] + np.cos(an) * q * wid[i], L * u[i], cz[i] + np.sin(an) * q * wid[i]] for i in range(nu) for q in v]); uu = np.repeat(u, nv); vv = np.tile(np.abs(v), nu)
        ms.append(Netz(V, gridF(nu, nv), ramp(np.clip(uu * 0.85 + vv * 0.3, 0, 1), st), a * (1 - vv ** 2) * np.minimum(1, uu * 7) * (1 - uu) ** 0.8))
    return total(ms)


def welle(r=1.0, w=0.2, st=FIRE, a=0.9, n=96, rings=8, y=0.03, wave=0.0):
    """Flache Druckwelle (Ring) in der XZ-Ebene, innen weich, außen heller."""
    ph = np.linspace(0, 2 * np.pi, n, endpoint=False); q = np.linspace(0, 1, rings)
    V = np.array([[(r - w + w * k + wave * np.sin(9 * p) * k) * np.cos(p), y + 0.04 * np.sin(np.pi * k), (r - w + w * k + wave * np.sin(9 * p) * k) * np.sin(p)] for k in q for p in ph]); t = np.repeat(q, n)
    return Netz(V, gridF(rings, n, True), ramp(1 - t, st), a * t ** 1.6 * np.minimum(1, (1 - t) * 8 + 0.25))


def kugel(sub=4):
    p = (1 + 5 ** 0.5) / 2; V = np.array([(-1, p, 0), (1, p, 0), (-1, -p, 0), (1, -p, 0), (0, -1, p), (0, 1, p), (0, -1, -p), (0, 1, -p), (p, 0, -1), (p, 0, 1), (-p, 0, -1), (-p, 0, 1)], float); V /= np.linalg.norm(V[0])
    F = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
    for _ in range(sub):
        E = np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); u, inv = np.unique(E, axis=0, return_inverse=True); M = V[u].sum(1); M /= np.linalg.norm(M, axis=1, keepdims=True); m = inv.ravel().reshape(3, -1) + len(V); V = np.vstack([V, M])
        F = np.vstack([np.stack(x, 1) for x in ((F[:, 0], m[0], m[2]), (F[:, 1], m[1], m[0]), (F[:, 2], m[2], m[1]), (m[0], m[1], m[2]))])
    return V, F


def brocken(r=0.3, sub=4, seed=1, heat=0.5, rough=0.16):
    """Lavagestein: zerklüftete Kugel, dunkler Basalt mit glühenden Rissen, Licht von oben eingerechnet."""
    V, F = kugel(sub); f1, f2, _ = worley(V + seed * 3.7 + 0.18 * np.sin(V[:, [1, 2, 0]] * 4 + seed), 0.95 if sub > 2 else 1.5, seed); g1, g2, _ = worley(V * 1.9 + seed, 0.5, seed + 5); crack = np.clip((f2 - f1) / ((0.1 + 0.08 * heat) * (1 if sub > 2 else 2.2)), 0, 1)
    rad = 1 + rough * (1 - f1 / 0.8) - 0.12 * (1 - crack) + 0.05 * (g2 - g1); P = V * rad[:, None] * r; N = vnormals(P, F); sh = 0.55 + 0.45 * np.clip(N @ np.array([0.3, 0.85, 0.42]), -0.4, 1)
    ro = (hexc('#3a2622') + (hexc('#6a4436') - hexc('#3a2622')) * np.clip((g2 - g1) * 2, 0, 1)[:, None]) * sh[:, None]; k = np.clip((1 - crack) ** 1.4 * (0.6 + 0.6 * heat) * (1 if sub > 2 else 0.6), 0, 1)[:, None]
    return Netz(P, F, ro * (1 - k) + ramp(crack, LAVA) * k)


def zacke(h=0.5, r=0.1, seed=1, n=14, rings=12):
    """Aufbrechender Basaltzacken mit glühendem Fuß."""
    rng = np.random.default_rng(seed); q = np.linspace(0, 1, rings); ph = np.linspace(0, 2 * np.pi, n, endpoint=False); fac = 1 + 0.28 * np.sin(np.round(ph * 1.6) * 2.4 + seed); lean = rng.uniform(-0.15, 0.15, 2)
    V = np.array([[r * (1 - k) ** 0.8 * f * np.cos(p) + lean[0] * h * k, h * k, r * (1 - k) ** 0.8 * f * np.sin(p) + lean[1] * h * k] for k in q for p, f in zip(ph, fac)]); t = np.repeat(q, n); sh = 0.65 + 0.35 * np.tile(np.cos(ph - 0.8), rings)
    c = hexc('#4a302a') * sh[:, None] * (0.7 + 0.5 * t[:, None]); k = np.clip(1 - t / 0.38, 0, 1)[:, None] ** 1.3; return Netz(V, gridF(rings, n, True), c * (1 - k) + ramp(1 - k[:, 0], LAVA) * k)


def risse(n=11, seed=2, a=1.0, r=0.95):
    """Glühende Risse strahlenförmig am Boden (XZ), nach außen dünner."""
    rng = np.random.default_rng(seed); ms = []
    for i in range(n):
        ang = i / n * 2 * np.pi + rng.uniform(-0.2, 0.2); L = r * rng.uniform(0.65, 1.0); m = 18; t = np.linspace(0.04, 1, m); a2 = ang + np.cumsum(rng.normal(0, 0.05, m)); c = np.stack([np.cos(a2) * t * L, np.full(m, 0.025), np.sin(a2) * t * L], 1)
        d = np.gradient(c, axis=0); s = np.stack([-d[:, 2], 0 * t, d[:, 0]], 1); s /= np.linalg.norm(s, axis=1, keepdims=True); w = 0.055 * (1 - t) ** 0.6 + 0.008; q = np.linspace(-1, 1, 5)
        V = np.array([c[j] + s[j] * w[j] * k for j in range(m) for k in q]); vv = np.tile(np.abs(q), m); ms.append(Netz(V, gridF(m, 5), ramp(vv * 0.8 + np.repeat(t, 5) * 0.2, LAVA), a * (1 - vv ** 1.5) * np.repeat(1 - t ** 3, 5)))
    return total(ms)


def funke(L=0.12, w=0.014): return zunge(L, w, [(0, '#fff6c8'), (1, '#ff7a1a')], 1.0, 1, 6, 3, 2, 0.02)


class FX:
    def __init__(self, fid, name, kind, desc): self.id, self.name, self.kind, self.desc, self.ph = fid, name, kind, desc, []

    def phase(self, name, dur, loop=False): p = dict(name=name, dur=dur, loop=loop, pcs=[]); self.ph.append(p); return lambda m, glow, fn=None: p['pcs'].append((m, glow, fn or (lambda u: {})))

    def write(self, glb, js, fps=30):
        g = GLB('RuneFX'); mats = [g.material('Core', rough=1.0, double=True, unlit=True), g.material('Glow', rough=1.0, double=True, unlit=True, blend=True)]; info, gates = {}, {}
        for p in self.ph:
            gate = g.node('gate_' + p['name'], s=(1, 1, 1)); g.j['nodes'][gate]['scale'] = [0, 0, 0]; J = [gate]; tris = 0
            for i in range(len(p['pcs'])): j = g.node(f"{p['name']}_{i}"); g.add_child(gate, j); J.append(j)
            prims = []
            for glow in (False, True):
                sel = [(i, m) for i, (m, gl, _) in enumerate(p['pcs']) if gl == glow]
                if not sel: continue
                V = np.vstack([m.V for _, m in sel]); C = np.hstack([np.clip(np.vstack([m.C for _, m in sel]), 0, 1) ** 2.2, np.clip(np.concatenate([m.A for _, m in sel]), 0, 1)[:, None]]); o = np.cumsum([0] + [len(m.V) for _, m in sel]); F = np.vstack([m.F + k for (_, m), k in zip(sel, o)])
                F = F[np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1) > 1e-12]; tris += len(F); jj = np.zeros((len(V), 4), np.uint8); jj[:, 0] = np.concatenate([np.full(len(m.V), i + 1) for i, m in sel]); W = np.zeros((len(V), 4), np.float32); W[:, 0] = 1
                prims.append({'pos': V, 'col': C, 'col16': True, 'joints': jj, 'weights': W, 'idx': F, 'mat': mats[glow]})
            sk = g.skin(J, [np.eye(4).reshape(-1)] * len(J), skeleton=gate); mn = g.node(p['name'], g.mesh(p['name'] + '_mesh', prims), skin=sk); g.j['scenes'][0]['nodes'] += [gate, mn]; gates[p['name']] = (gate, J); info[p['name']] = {'duration': round(p['dur'], 3), 'loop': p['loop'], 'triangles': tris}
        for p in self.ph:
            n = max(2, int(round(p['dur'] * fps)) + 1); T = np.linspace(0, p['dur'], n); ch = [(gt, 'scale', T, np.full((n, 3), 1.0 if o == p['name'] else 0.0), 'STEP') for o, (gt, _) in gates.items()]
            for i, (_, _, fn) in enumerate(p['pcs']):
                S = [fn(t / p['dur']) for t in T]; j = gates[p['name']][1][i + 1]
                kn = [(j, 'translation', T, [np.asarray(s.get('t', (0, 0, 0)), float) for s in S]), (j, 'rotation', T, qfix([quat_euler(*s.get('r', (0, 0, 0))) for s in S])), (j, 'scale', T, [np.broadcast_to(np.maximum(np.asarray(s.get('s', 1.0), float), 1e-4), 3) for s in S])]
                for nd, pa, tm, vals in kn:   # unbewegte Kanäle brauchen nur Anfang und Ende
                    vals = np.array(vals); ch.append((nd, pa, tm, vals) if np.ptp(vals, 0).max() > 1e-6 else (nd, pa, tm[[0, -1]], vals[[0, -1]]))
            g.animation(p['name'], ch)
        size = g.save(glb); json.dump({'id': self.id, 'parts': [p['name'] for p in self.ph], 'frames': {}, 'fps': fps, 'additive': True, 'clips': info, 'blend': {'Core': 'opaque', 'Glow': 'additive'}}, open(js, 'w'), indent=2, ensure_ascii=False); return size, info


ALL = []
fx = lambda f: (ALL.append(f), f)[1]
rnd = lambda s: np.random.default_rng(s)


def funken(add, n, R, seed, up=1.0, L=0.14, g=1.0, t1=1.0):
    r = rnd(seed)
    for _ in range(n):
        d = r.normal(size=3); d[1] = abs(d[1]) * up + 0.3; d /= np.linalg.norm(d); sp = R * r.uniform(0.5, 1); yaw = np.degrees(np.arctan2(d[0], d[2])); pit = np.degrees(np.arccos(d[1])); s0 = r.uniform(0.6, 1.3)
        add(funke(L, L * 0.12).r(pit, yaw, 0), True, lambda u, d=d, sp=sp, s0=s0: {'t': d * sp * out(u / t1) - np.array([0, g * 0.8, 0]) * (u / t1) ** 2 * sp, 's': s0 * (1 - ease((u / t1 - 0.45) / 0.55))})


def rauch(add, n, R, seed, r0=0.35, rise=0.6, a=0.28, col=(('#5a3a30', '#2a1a18'))):
    r = rnd(seed); st = [(0, col[0]), (1, col[1])]
    for i in range(n):
        an = i / n * 2 * np.pi + r.uniform(-0.2, 0.2); k = r.uniform(0.8, 1.2); add(puff(r0 * k, st, a, seed + i, 20, 5), True, lambda u, an=an, k=k: {'t': (np.cos(an) * R * out(u) * k, 0.12 + rise * u * k, np.sin(an) * R * out(u) * k), 's': (0.4 + 1.2 * out(u)) * (1 - ease((u - 0.45) / 0.55)), 'r': (0, 90 * u * k, 40 * u)})


@fx
def drachenhieb():
    f = FX('drachenhieb', 'Drachenhieb', 'Nahkampf', 'Atk 0: vier glühende Krallenspuren reißen von rechts nach links durch die Luft (area, Radius 1, vorn = -Z) und Treffer mit Funken (impact).'); add = f.phase('area', 0.6)
    for k in range(4):
        n = 64; ph = np.linspace(np.radians(-65), np.radians(65), n); q = np.linspace(-1, 1, 7); R = 0.98 - 0.075 * k; y = 0.42 - 0.085 * k; w = 0.036 * np.sin(np.linspace(0, np.pi, n)) ** 0.6; tilt = 0.16 * np.linspace(1, -1, n)
        V = np.array([[np.sin(p) * (R + w[i] * c), y + tilt[i] + w[i] * c * 0.5, -np.cos(p) * (R + w[i] * c)] for i, p in enumerate(ph) for c in q]); vv = np.tile(np.abs(q), n); uu = np.repeat(np.linspace(0, 1, n), 7)
        add(Netz(V, gridF(n, 7), ramp(vv * 0.75, FIRE), (1 - vv ** 2) * (0.25 + 0.75 * (1 - uu))), True, lambda u, k=k: {'r': (0, -70 + 100 * out((u - 0.03 * k) / 0.55), 0), 's': np.array([1, 1, 1]) * pop(u, 0.03 * k, 0.12 + 0.03 * k, 0.5, 1.0)})
    r = rnd(4)
    for i in range(24):
        a0 = np.radians(r.uniform(-60, 60)); L = r.uniform(0.05, 0.1); v = r.uniform(0.1, 0.35); s0 = 0.1 + 0.35 * (np.degrees(a0) + 60) / 120; add(funke(L, L * 0.13).r(0, 0, 70), True, lambda u, a0=a0, v=v, s0=s0: {'t': (-np.sin(a0) * (0.85 + v * u), 0.3 + v * (u - s0) - 0.5 * max(0, u - s0) ** 2, -np.cos(a0) * (0.85 + v * u)), 's': pop(u, s0, s0 + 0.08, s0 + 0.25, s0 + 0.55), 'r': (0, 90 * u, 0)})
    add = f.phase('impact', 0.6); add(puff(0.75, a=0.55, seed=3, n=32, rings=8), True, lambda u: {'s': 0.3 + 1.1 * out(u * 1.6) * (1 - ease((u - 0.35) / 0.4)), 'r': (0, 60 * u, 0)}); funken(add, 26, 1.2, 5, 0.6)
    for k in range(8): add(zunge(0.6, 0.12, seed=20 + k).r(60 + 20 * (k % 2), 45 * k, 0), True, lambda u: {'s': pop(u, 0, 0.18, 0.3, 0.8)})
    return f


@fx
def drachensturz():
    f = FX('drachensturz', 'Drachensturz', 'Fläche', 'Atk 1, Landung nach dem Sprung: Druckwelle, aufbrechende Basaltzacken, glühende Risse und hochspritzende Lavabrocken (area, Radius 1 = Trefferradius, im Spiel 4,4) sowie die Staubwolke beim Absprung (cast).'); add = f.phase('area', 1.8)
    add(welle(1.0, 0.34), True, lambda u: {'s': np.array([1, 1.4, 1]) * (0.12 + 1.0 * out(u / 0.3)) * (1 - ease((u - 0.28) / 0.22))}); add(welle(0.8, 0.25, LAVA, 0.7), True, lambda u: {'s': (0.1 + 1.1 * out((u - 0.06) / 0.34)) * (1 - ease((u - 0.34) / 0.2)) * (u > 0.06)}); add(risse(13), True, lambda u: {'s': np.array([1, 1, 1]) * out(u / 0.2) * (1 - 0.0 * u), 't': (0, -0.05 * ease((u - 0.75) / 0.25), 0)}); add(scheibe(0.95, LAVA, 48, 10, 0.4).r(-90, 0, 0).t(0, 0.02, 0), True, lambda u: {'s': pop(u, 0, 0.12, 0.45, 1.0)})
    r = rnd(8)
    for k in range(20):
        an = k / 20 * 2 * np.pi + r.uniform(-0.1, 0.1); R = 0.62 + 0.3 * (k % 2) + r.uniform(-0.05, 0.05); h = r.uniform(0.22, 0.42); add(zacke(h, 0.075, k).r(0, 0, 0).r(np.degrees(np.sin(an)) * 0.38, 0, -np.degrees(np.cos(an)) * 0.38).t(np.cos(an) * R, 0, np.sin(an) * R), False, lambda u, h=h, R=R: {'t': (0, -0.045 - h * 1.25 * (1 - out((u - 0.03 - 0.1 * R) / 0.1)) - h * 1.25 * ease((u - 0.74) / 0.24), 0)})
    for k in range(12):
        an = r.uniform(0, 6.283); v = r.uniform(0.5, 1.05); up = r.uniform(0.8, 1.5); add(brocken(r.uniform(0.03, 0.065), 2, k + 2, 0.5), False, lambda u, an=an, v=v, up=up: {'t': (np.cos(an) * v * u * 1.5, max(-0.1, 4 * up * u * 1.3 * (0.75 - u * 1.3)), np.sin(an) * v * u * 1.5), 'r': (500 * u, 300 * u, 0), 's': 1 - ease((u - 0.5) / 0.15)})
    funken(add, 30, 1.3, 3, 1.3, 0.1, 1.0, 0.8); rauch(add, 12, 0.95, 40, 0.28, 0.35); add = f.phase('cast', 0.9); rauch(add, 10, 0.8, 60, 0.3, 0.4, 0.3); add(welle(0.8, 0.22, a=0.6), True, lambda u: {'s': (0.2 + 1.0 * out(u / 0.6)) * (1 - ease((u - 0.4) / 0.4))}); funken(add, 14, 0.8, 9, 1, 0.1); return f


@fx
def hoellenglut():
    f = FX('hoellenglut', 'Höllenglut', 'Geschoss', 'Atk 2: Glut sammelt sich im Maul (cast), der Lavaball fliegt mit langem Flammenschweif (flight, Projektil hglut) und zerplatzt (impact).'); add = f.phase('cast', 0.8)
    add(puff(0.42, a=0.75, seed=1, n=32, rings=8), True, lambda u: {'s': 0.15 + 0.95 * ease(u) + 0.06 * np.sin(u * 40), 'r': (0, 120 * u, 200 * u)}); add(brocken(0.17, 4, 3, 1.0), False, lambda u: {'s': ease((u - 0.15) / 0.8) + 1e-3, 'r': (200 * u, 300 * u, 0)}); r = rnd(2)
    for k in range(22): d = r.normal(size=3); d /= np.linalg.norm(d); s0 = r.uniform(0, 0.45); add(puff(0.05, a=0.9, seed=k, n=10, rings=4), True, lambda u, d=d, s0=s0: {'t': d * 0.9 * (1 - ease((u - s0) / 0.5)), 's': pop(u, s0, s0 + 0.15, s0 + 0.4, s0 + 0.5)})
    add = f.phase('flight', 0.6, True); add(brocken(0.21, 4, 7, 1.0), False, lambda u: {'r': (360 * u, 0, 360 * u)}); add(puff(0.5, a=0.6, seed=5, n=32, rings=8), True, lambda u: {'s': 1 + 0.08 * np.sin(12.566 * u), 'r': (0, 0, 360 * u)})
    for k in range(9): add(zunge(1.25 - 0.09 * (k % 3), 0.17, seed=k + 3, nu=22, nv=7).r(90, 0, 0).t(0.09 * np.cos(k * 0.698), 0.09 * np.sin(k * 0.698), -0.05), True, lambda u, k=k: {'r': (0, 0, 360 * u * (1 if k % 2 else -1)), 's': np.array([1, 1, 1 + 0.12 * np.sin(12.566 * u + k)])})
    for k in range(14): o = k / 14; a = k * 2.4; add(funke(0.12, 0.014).r(90, 0, 0), True, lambda u, o=o, a=a: {'t': (np.cos(a) * 0.17 * (1 + (u + o) % 1), np.sin(a) * 0.17 * (1 + (u + o) % 1), 1.5 * ((u + o) % 1)), 's': 1.2 * (1 - (u + o) % 1)})
    add = f.phase('impact', 1.0); add(puff(1.0, a=0.55, seed=9, n=40, rings=9), True, lambda u: {'s': (0.2 + 0.95 * out(u / 0.25)) * (1 - ease((u - 0.2) / 0.4)), 'r': (0, 80 * u, 30 * u)}); add(welle(1.0, 0.3), True, lambda u: {'s': (0.15 + out(u / 0.4)) * (1 - ease((u - 0.35) / 0.3))}); r = rnd(6)
    for k in range(14): add(zunge(0.95, 0.2, seed=k + 30).r(r.uniform(5, 80), k * 25.7, 0), True, lambda u, k=k: {'s': pop(u, 0.02 * (k % 3), 0.16, 0.24, 0.6 + 0.02 * k)})
    for k in range(10): an = r.uniform(0, 6.283); v = r.uniform(0.6, 1.2); add(brocken(r.uniform(0.04, 0.08), 2, k + 11, 0.5), False, lambda u, an=an, v=v: {'t': (np.cos(an) * v * u, max(0.03, 2.4 * v * u * (0.72 - u)), np.sin(an) * v * u), 'r': (600 * u, 200 * u, 0), 's': 1 - ease((u - 0.65) / 0.3)})
    funken(add, 28, 1.4, 12); rauch(add, 7, 0.6, 70, 0.35, 0.8); return f


@fx
def hoellenatem():
    f = FX('hoellenatem', 'Höllenatem', 'Kegel', 'Atk 4: Glutfunken strömen ins Maul (cast, 1,05 s Ausholen), dann der Feuerstrom als Kegel nach -Z (area, Schleife, 1 m lang und am Ende 0,45 m Radius; im Spiel scale = [12, 12, 12]) und züngelnde Flammen am Boden (impact).'); add = f.phase('cast', 1.05); r = rnd(1)
    for k in range(40): d = r.normal(size=3); d[2] = -abs(d[2]) - 0.3; d /= np.linalg.norm(d); s0 = r.uniform(0, 0.6); R = r.uniform(0.7, 1.3); add(funke(0.16, 0.02).r(np.degrees(np.arccos(d[1])), np.degrees(np.arctan2(d[0], d[2])), 0), True, lambda u, d=d, s0=s0, R=R: {'t': d * R * (1 - ease((u - s0) / 0.38)), 's': 1.2 * pop(u, s0, s0 + 0.1, s0 + 0.28, s0 + 0.38)})
    add(puff(0.4, a=0.85, seed=2, n=32, rings=8), True, lambda u: {'s': 0.1 + 0.9 * ease(u) + 0.05 * np.sin(u * 50), 'r': (0, 0, 300 * u)}); add = f.phase('area', 0.8, True)
    for k in range(6): add(zunge(0.98 - 0.05 * (k % 2), 0.1, [(0, '#ffe9a0'), (0.3, '#ffb840'), (0.7, '#ff7a1c'), (1, '#ff5a10')], 0.14, k + 50, 34, 9, 3, 0.05).r(-90, 0, 0), True, lambda u, k=k: {'r': (0, 0, 360 * u * (1 if k % 2 else -1) + 60 * k), 's': np.array([1 + 0.15 * np.sin(6.283 * (2 * u + k / 6)), 1 + 0.15 * np.cos(6.283 * (2 * u + k / 6)), 1])})
    for k in range(14): an = k * 2.399; sp = 0.3 * np.sqrt((k + 0.5) / 14); add(zunge(1.02, 0.085, [(0, '#ffb040'), (0.35, '#ff7a1c'), (0.75, '#ee3a0a'), (1, '#8a1204')], 0.16, k + 80, 30, 7, 3, 0.1).r(-90, 0, 0).r(np.degrees(np.sin(an) * sp) * 1.15, -np.degrees(np.cos(an) * sp) * 1.15, 0), True, lambda u, k=k: {'r': (0, 0, 14 * np.sin(6.283 * (u + k / 14))), 's': np.array([1, 1, 0.9 + 0.1 * np.sin(6.283 * (3 * u + k / 7))])})
    for k in range(32):   # Feuerballen wandern den Kegel entlang und wachsen
        o = (k * 0.618) % 1; an = k * 2.399; sp = 0.36 * np.sqrt((k % 11 + 0.5) / 11); add(puff(0.17, [(0, '#ffd070'), (0.4, '#ff8a20'), (0.75, '#e03a08'), (1, '#5a0c02')], 0.22, k, 18, 5), True, lambda u, o=o, an=an, sp=sp: (lambda v: {'t': (np.cos(an) * sp * v, np.sin(an) * sp * v + 0.05 * v * v, -v * 0.98), 's': (0.18 + 0.95 * v) * min(1, v * 8) * min(1, (1 - v) * 5), 'r': (0, 0, 360 * v + an * 50)})((u + o) % 1))
    for k in range(36): o = (k * 0.382) % 1; an = k * 2.1; sp = 0.44 * np.sqrt((k % 9 + 0.5) / 9); add(funke(0.05, 0.004).r(-90, 0, 0), True, lambda u, o=o, an=an, sp=sp: (lambda v: {'t': (np.cos(an) * sp * v, np.sin(an) * sp * v, -v * 1.05), 's': min(1, v * 9) * (1 - v ** 3) + 1e-3})((2 * u + o) % 1))
    add = f.phase('impact', 1.4); r = rnd(3)
    for k in range(26): x, z = r.uniform(-0.8, 0.8, 2); L = r.uniform(0.35, 0.8) * (1.2 - 0.6 * np.hypot(x, z)); add(zunge(L, 0.14, seed=k + 120, nu=16, nv=5).t(x, 0, z).t(-x, 0, -z), True, lambda u, x=x, z=z, k=k: {'t': (x, 0, z), 's': np.array([1, 1 + 0.2 * np.sin(u * 40 + k), 1]) * pop(u, 0.02 * (k % 5), 0.15 + 0.02 * (k % 5), 0.5, 1.0), 'r': (0, 90 * u, 0)})
    add(scheibe(1.0, LAVA, 40, 8, 0.5).r(-90, 0, 0).t(0, 0.02, 0), True, lambda u: {'s': pop(u, 0, 0.15, 0.4, 1.0)}); return f


@fx
def lavaeruption():
    f = FX('lavaeruption', 'Lavaeruption', 'Fläche', 'Atk 3: der Boden reißt auf und blubbert (cast, Ansage, Radius 1; im Spiel 2,7), dann schießt eine Lavafontäne hoch (impact) und ein Glutsee bleibt stehen (area, Schleife; im Spiel 2,2).'); add = f.phase('cast', 1.2)
    add(risse(11, 5), True, lambda u: {'s': np.array([1, 1, 1]) * (0.1 + 0.9 * out(u / 0.8)), 'r': (0, 0, 0)}); add(welle(1.0, 0.09, LAVA, 0.95), True); add(welle(1.0, 0.16, LAVA, 0.7), True, lambda u: {'s': np.array([1, 1, 1]) * (1 - 0.93 * u)}); add(scheibe(1.0, LAVA, 48, 9, 0.45).r(-90, 0, 0).t(0, 0.015, 0), True, lambda u: {'s': 0.2 + 0.8 * ease(u) + 0.03 * np.sin(u * 45)}); r = rnd(7)
    for k in range(14): x, z = r.uniform(-0.55, 0.55, 2); s0 = r.uniform(0, 0.7); add(brocken(0.07, 2, k + 40, 0.5), False, lambda u, x=x, z=z, s0=s0: {'t': (x, 0.09 * ease((u - s0) / 0.2) - 0.09, z), 's': np.array([1, 0.6, 1]) * (0.1 + 1.3 * ease((u - s0) / 0.2)) * (u < s0 + 0.28)})
    add = f.phase('impact', 1.5)
    for k in range(16): L = r.uniform(1.4, 2.6); add(zunge(L, 0.2, [(0, '#ffc050'), (0.4, '#ff7a1c'), (0.8, '#ea3408'), (1, '#7a1002')], 0.26, k + 150, 24, 7).r(r.uniform(0, 13), k * 22.5, 0).t(0.16 * np.cos(k * 1.2), 0, 0.16 * np.sin(k * 1.2)), True, lambda u, k=k: {'s': np.array([1 + 0.3 * u, 1, 1 + 0.3 * u]) * np.array([1, pop(u, 0.012 * k, 0.15 + 0.012 * k, 0.32, 0.85), 1]), 'r': (0, 70 * u, 0)})
    for k in range(26): an = r.uniform(0, 6.283); v = r.uniform(0.25, 1.0); up = r.uniform(1.2, 2.5); add(brocken(r.uniform(0.035, 0.085), 2, k + 60, 0.5), False, lambda u, an=an, v=v, up=up: {'t': (np.cos(an) * v * u, max(-0.1, 4 * up * u * (0.92 - u)), np.sin(an) * v * u), 'r': (700 * u, 0, 300 * u), 's': 1 - ease((u - 0.8) / 0.15)})
    add(welle(1.0, 0.3), True, lambda u: {'s': (0.1 + 1.0 * out(u / 0.25)) * (1 - ease((u - 0.2) / 0.25))}); funken(add, 34, 2.2, 14, 2.2, 0.13); rauch(add, 8, 0.7, 90, 0.35, 1.4); add = f.phase('area', 2.0, True)
    add(scheibe(1.0, LAVA, 56, 11, 0.95, 0.9, 0.12, 4).r(-90, 0, 0).t(0, 0.02, 0), True, lambda u: {'s': np.array([1, 1, 1]) * (1 + 0.025 * np.sin(12.566 * u))}); add(risse(9, 9, 0.8, 0.98), True, lambda u: {'r': (0, 0, 0), 's': np.array([1, 1, 1]) * (1 + 0.02 * np.sin(6.283 * u))})
    for k in range(14): x, z = np.cos(k * 2.4) * 0.8 * np.sqrt((k + 0.5) / 14), np.sin(k * 2.4) * 0.8 * np.sqrt((k + 0.5) / 14); add(zunge(0.42, 0.1, seed=k + 200, nu=14, nv=5), True, lambda u, x=x, z=z, k=k: (lambda v: {'t': (x, 0.01, z), 's': np.array([1, 1, 1]) * (np.sin(np.pi * v) + 1e-3), 'r': (0, 120 * v, 0)})((u + k * 0.618) % 1))
    return f


@fx
def hoellenmeteor():
    f = FX('hoellenmeteor', 'Höllenmeteor', 'Geschoss', 'Atk 3 in der letzten Phase: Ansage mit zusammenlaufendem Glutring (area, Radius 1; im Spiel 3), der brennende Fels mit Feuerschweif (flight, fällt nach -Z, also dir nach unten) und der Einschlag (impact).'); add = f.phase('area', 1.2)
    add(welle(1.0, 0.08, LAVA, 1.0), True); add(scheibe(1.0, LAVA, 48, 9, 0.35).r(-90, 0, 0).t(0, 0.015, 0), True, lambda u: {'s': 0.4 + 0.6 * u + 0.03 * np.sin(u * 40)})
    for k in range(3): add(welle(1.0, 0.12, LAVA, 0.75), True, lambda u, k=k: (lambda v: {'s': np.array([1, 1, 1]) * (1.0 - 0.95 * ease(v)) * (v > 0)})(np.clip(u * 1.6 - 0.3 * k, 0, 1)))
    for k in range(12): an = k / 12 * 360; add(zunge(0.3, 0.05, LAVA, 0.95, 5, 12, 5, 1, 0.0).r(-90, 0, 0).t(0, 0.03, 0.98).r(0, an, 0), True, lambda u: {'r': (0, 60 * u, 0), 's': np.array([1, 1, 1]) * (1 + 0.04 * np.sin(u * 40))})
    add = f.phase('flight', 0.6, True); add(brocken(0.62, 5, 21, 0.8, 0.22), False, lambda u: {'r': (0, 0, 360 * u)}); add(puff(1.15, a=0.5, seed=8, n=40, rings=9), True, lambda u: {'s': 1 + 0.06 * np.sin(12.566 * u), 'r': (0, 0, -360 * u)})
    for k in range(16): add(zunge(3.4 - 0.5 * (k % 4), 0.42, seed=k + 230, nu=30, nv=7, bend=0.09).r(90, 0, 0).t(0.36 * np.cos(k * 0.393), 0.36 * np.sin(k * 0.393), -0.3), True, lambda u, k=k: {'r': (0, 0, 360 * u * (1 if k % 2 else -1)), 's': np.array([1, 1, 1 + 0.1 * np.sin(12.566 * u + k)])})
    for k in range(20): o = (k * 0.618) % 1; a = k * 2.4; add(funke(0.3, 0.03).r(90, 0, 0), True, lambda u, o=o, a=a: (lambda v: {'t': (np.cos(a) * 0.5 * (1 + v), np.sin(a) * 0.5 * (1 + v), 3.5 * v), 's': 1.3 * (1 - v) + 1e-3})((u + o) % 1))
    add = f.phase('impact', 1.6); r = rnd(17); add(puff(1.0, a=0.55, seed=19, n=44, rings=10), True, lambda u: {'t': (0, 0.2, 0), 's': (0.15 + 1.0 * out(u / 0.18)) * (1 - ease((u - 0.15) / 0.3)), 'r': (0, 60 * u, 0)}); add(welle(1.0, 0.36), True, lambda u: {'s': (0.1 + 1.05 * out(u / 0.28)) * (1 - ease((u - 0.24) / 0.22))}); add(risse(14, 12), True, lambda u: {'s': np.array([1, 1, 1]) * out(u / 0.12), 't': (0, -0.05 * ease((u - 0.8) / 0.2), 0)}); add(scheibe(0.8, LAVA, 44, 9, 0.6).r(-90, 0, 0).t(0, 0.02, 0), True, lambda u: {'s': pop(u, 0, 0.1, 0.5, 1.0)})
    for k in range(18): add(zunge(1.15, 0.2, seed=k + 260, nu=20).r(r.uniform(0, 65), k * 20, 0), True, lambda u, k=k: {'s': pop(u, 0.008 * k, 0.12, 0.2, 0.5 + 0.01 * k)})
    for k in range(22): an = r.uniform(0, 6.283); v = r.uniform(0.5, 1.4); up = r.uniform(0.5, 1.4); add(brocken(r.uniform(0.04, 0.12), 2, k + 90, 0.5), False, lambda u, an=an, v=v, up=up: {'t': (np.cos(an) * v * u, max(0.02, 4 * up * u * (0.72 - u)), np.sin(an) * v * u), 'r': (600 * u, 250 * u, 0), 's': 1 - ease((u - 0.72) / 0.2)})
    funken(add, 36, 1.7, 31, 1.4, 0.13); rauch(add, 12, 0.85, 110, 0.34, 0.8); return f


@fx
def drachengebruell():
    f = FX('drachengebruell', 'Drachengebrüll', 'Fläche', 'Brüllen beim Phasenwechsel (66 % und 33 %): Schallwellen aus Glut aus dem Maul nach -Z (cast) und Druckringe mit Flammenkranz um den Drachen (area, Radius 1).'); add = f.phase('cast', 1.4)
    for k in range(6): add(welle(1.0, 0.22, FIRE, 0.55, 72, 7, 0.0, 0.03).r(90, 0, 0), True, lambda u, k=k: (lambda v: {'t': (0, 0, -3.2 * out(v)), 's': np.array([1, 1, 1]) * (0.12 + 1.1 * out(v)) * (v > 0) * (1 - ease((v - 0.5) / 0.5)) + 1e-3})(np.clip((u - 0.1 * k) / 0.5, 0, 1)))
    r = rnd(23)
    for k in range(34): an = r.uniform(0, 6.283); s0 = r.uniform(0, 0.6); w = r.uniform(0.2, 0.9); add(funke(0.2, 0.02).r(-90, 0, 0), True, lambda u, an=an, s0=s0, w=w: (lambda v: {'t': (np.cos(an) * w * v, np.sin(an) * w * v, -3 * v), 's': pop(v, 0, 0.1, 0.4, 1.0)})(np.clip((u - s0) / 0.4, 0, 1)))
    add = f.phase('area', 1.8)
    for k in range(4): add(welle(1.0, 0.24, FIRE, 0.8, 110, 8, 0.03, 0.02), True, lambda u, k=k: (lambda v: {'s': np.array([1, 2, 1]) * (0.1 + 0.95 * out(v)) * (v > 0) * (1 - ease((v - 0.45) / 0.5)) + 1e-3, 'r': (0, 30 * v, 0)})(np.clip((u - 0.16 * k) / 0.45, 0, 1)))
    for k in range(36): an = k / 36 * 2 * np.pi; L = 0.26 + 0.14 * ((k * 7) % 5) / 4; add(zunge(L, 0.075, seed=k + 300, nu=16, nv=5), True, lambda u, an=an, k=k: {'t': (np.cos(an) * (0.25 + 0.65 * out(u / 0.6)), 0, np.sin(an) * (0.25 + 0.65 * out(u / 0.6))), 's': np.array([1, 1 + 0.2 * np.sin(u * 40 + k), 1]) * pop(u, 0.01 * (k % 6), 0.2, 0.45, 0.95), 'r': (0, 160 * u, 0)})
    add(scheibe(1.0, LAVA, 56, 9, 0.4).r(-90, 0, 0).t(0, 0.015, 0), True, lambda u: {'s': pop(u, 0, 0.25, 0.45, 1.0)}); funken(add, 30, 1.2, 33, 2.0, 0.09); return f


@fx
def atembann():
    f = FX('atembann', 'Atembann', 'Warnung', 'Ansage des Feueratems: glühender Keil am Boden nach -Z (area, Schleife, 1 m lang, halber Öffnungswinkel 0,42 rad; im Spiel scale = [12, 1, 12]). Ersetzt l3wedge.'); add = f.phase('area', 1.0, True); H = 0.42; n, m = 28, 30
    ph = np.linspace(-H, H, n); q = np.linspace(0.05, 1, m); V = np.array([[np.sin(p) * k, 0.004, -np.cos(p) * k] for k in q for p in ph]); e = np.tile(np.abs(ph) / H, m); t = np.repeat(q, n); add(Netz(V, gridF(m, n), ramp(1 - e * 0.8, LAVA), 0.1 + 0.55 * np.maximum(e ** 9, np.clip((t - 0.94) / 0.06, 0, 1) ** 2)), True)
    for k in range(4):
        q2 = np.linspace(0, 1, 7); V = np.array([[np.sin(p) * (1 - 0.1 * (1 - c)), 0.006, -np.cos(p) * (1 - 0.1 * (1 - c))] for c in q2 for p in ph]); tt = np.repeat(q2, n); add(Netz(V, gridF(7, n), ramp(1 - tt, LAVA), 0.8 * tt ** 1.5 * (1 - np.tile(np.abs(ph) / H, 7) ** 6)), True, lambda u, k=k: (lambda v: {'s': np.array([1, 1, 1]) * (0.08 + 0.9 * v) * (np.sin(np.pi * v) > 0.04) + 1e-4})((u + k / 4) % 1))
    return f

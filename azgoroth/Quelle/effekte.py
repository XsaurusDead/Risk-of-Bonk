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

    def write(self, glb, js, fps=20):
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
    f = FX('drachenhieb', 'Drachenhieb', 'Nahkampf', 'Prankenhieb und Krallenfolge: vier glühende Krallenspuren reißen von rechts nach links durch die Luft (area, Radius 1, vorn = -Z) und Treffer mit Funken (impact).'); add = f.phase('area', 0.6)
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
    f = FX('drachensturz', 'Drachensturz', 'Fläche', 'Landung nach Sprung, Sturzflug und Stampfer: Druckwelle, aufbrechende Basaltzacken, glühende Risse und hochspritzende Lavabrocken (area, Radius 1 = Trefferradius, im Spiel 4,4) sowie die Staubwolke beim Absprung (cast).'); add = f.phase('area', 1.8)
    add(welle(1.0, 0.34), True, lambda u: {'s': np.array([1, 1.4, 1]) * (0.12 + 1.0 * out(u / 0.3)) * (1 - ease((u - 0.28) / 0.22))}); add(welle(0.8, 0.25, LAVA, 0.7), True, lambda u: {'s': (0.1 + 1.1 * out((u - 0.06) / 0.34)) * (1 - ease((u - 0.34) / 0.2)) * (u > 0.06)}); add(risse(13), True, lambda u: {'s': np.array([1, 1, 1]) * out(u / 0.2) * (1 - 0.0 * u), 't': (0, -0.05 * ease((u - 0.75) / 0.25), 0)}); add(scheibe(0.95, LAVA, 48, 10, 0.4).r(-90, 0, 0).t(0, 0.02, 0), True, lambda u: {'s': pop(u, 0, 0.12, 0.45, 1.0)})
    r = rnd(8)
    for k in range(20):
        an = k / 20 * 2 * np.pi + r.uniform(-0.1, 0.1); R = 0.62 + 0.3 * (k % 2) + r.uniform(-0.05, 0.05); h = r.uniform(0.22, 0.42); add(zacke(h, 0.075, k).r(0, 0, 0).r(np.degrees(np.sin(an)) * 0.38, 0, -np.degrees(np.cos(an)) * 0.38).t(np.cos(an) * R, 0, np.sin(an) * R), False, lambda u, h=h, R=R: {'t': (0, -0.045 - h * 1.25 * (1 - out((u - 0.03 - 0.1 * R) / 0.1)) - h * 1.25 * ease((u - 0.74) / 0.24), 0)})
    for k in range(12):
        an = r.uniform(0, 6.283); v = r.uniform(0.5, 1.05); up = r.uniform(0.8, 1.5); add(brocken(r.uniform(0.03, 0.065), 2, k + 2, 0.5), False, lambda u, an=an, v=v, up=up: {'t': (np.cos(an) * v * u * 1.5, max(-0.1, 4 * up * u * 1.3 * (0.75 - u * 1.3)), np.sin(an) * v * u * 1.5), 'r': (500 * u, 300 * u, 0), 's': 1 - ease((u - 0.5) / 0.15)})
    funken(add, 30, 1.3, 3, 1.3, 0.1, 1.0, 0.8); rauch(add, 12, 0.95, 40, 0.28, 0.35); add = f.phase('cast', 0.9); rauch(add, 10, 0.8, 60, 0.3, 0.4, 0.3); add(welle(0.8, 0.22, a=0.6), True, lambda u: {'s': (0.2 + 1.0 * out(u / 0.6)) * (1 - ease((u - 0.4) / 0.4))}); funken(add, 14, 0.8, 9, 1, 0.1); return f


@fx
def hoellenglut():
    f = FX('hoellenglut', 'Höllenglut', 'Geschoss', 'Glutbälle: Glut sammelt sich im Maul (cast), der Lavaball fliegt mit langem Flammenschweif (flight, Projektil hglut) und zerplatzt (impact).'); add = f.phase('cast', 0.8)
    add(puff(0.42, a=0.75, seed=1, n=32, rings=8), True, lambda u: {'s': 0.15 + 0.95 * ease(u) + 0.06 * np.sin(u * 40), 'r': (0, 120 * u, 200 * u)}); add(brocken(0.17, 4, 3, 1.0), False, lambda u: {'s': ease((u - 0.15) / 0.8) + 1e-3, 'r': (200 * u, 300 * u, 0)}); r = rnd(2)
    for k in range(22): d = r.normal(size=3); d /= np.linalg.norm(d); s0 = r.uniform(0, 0.45); add(puff(0.05, a=0.9, seed=k, n=10, rings=4), True, lambda u, d=d, s0=s0: {'t': d * 0.9 * (1 - ease((u - s0) / 0.5)), 's': pop(u, s0, s0 + 0.15, s0 + 0.4, s0 + 0.5)})
    add = f.phase('flight', 0.6, True); add(brocken(0.21, 3, 7, 1.0), False, lambda u: {'r': (360 * u, 0, 360 * u)}); add(puff(0.5, a=0.6, seed=5, n=32, rings=8), True, lambda u: {'s': 1 + 0.08 * np.sin(12.566 * u), 'r': (0, 0, 360 * u)})
    for k in range(7): add(zunge(1.25 - 0.09 * (k % 3), 0.19, seed=k + 3, nu=14, nv=5).r(90, 0, 0).t(0.09 * np.cos(k * 0.898), 0.09 * np.sin(k * 0.898), -0.05), True, lambda u, k=k: {'r': (0, 0, 360 * u * (1 if k % 2 else -1)), 's': np.array([1, 1, 1 + 0.12 * np.sin(12.566 * u + k)])})
    for k in range(14): o = k / 14; a = k * 2.4; add(funke(0.12, 0.014).r(90, 0, 0), True, lambda u, o=o, a=a: {'t': (np.cos(a) * 0.17 * (1 + (u + o) % 1), np.sin(a) * 0.17 * (1 + (u + o) % 1), 1.5 * ((u + o) % 1)), 's': 1.2 * (1 - (u + o) % 1)})
    add = f.phase('impact', 1.0); add(puff(1.0, a=0.55, seed=9, n=40, rings=9), True, lambda u: {'s': (0.2 + 0.95 * out(u / 0.25)) * (1 - ease((u - 0.2) / 0.4)), 'r': (0, 80 * u, 30 * u)}); add(welle(1.0, 0.3), True, lambda u: {'s': (0.15 + out(u / 0.4)) * (1 - ease((u - 0.35) / 0.3))}); r = rnd(6)
    for k in range(14): add(zunge(0.95, 0.2, seed=k + 30, nu=14, nv=5).r(r.uniform(5, 80), k * 25.7, 0), True, lambda u, k=k: {'s': pop(u, 0.02 * (k % 3), 0.16, 0.24, 0.6 + 0.02 * k)})
    for k in range(10): an = r.uniform(0, 6.283); v = r.uniform(0.6, 1.2); add(brocken(r.uniform(0.04, 0.08), 2, k + 11, 0.5), False, lambda u, an=an, v=v: {'t': (np.cos(an) * v * u, max(0.03, 2.4 * v * u * (0.72 - u)), np.sin(an) * v * u), 'r': (600 * u, 200 * u, 0), 's': 1 - ease((u - 0.65) / 0.3)})
    funken(add, 28, 1.4, 12); rauch(add, 7, 0.6, 70, 0.35, 0.8); return f


@fx
def hoellenatem():
    f = FX('hoellenatem', 'Höllenatem', 'Kegel', 'Feueratem beider Formen: Glutfunken strömen ins Maul (cast, 1,05 s Ausholen), dann der Feuerstrom als Kegel nach -Z (area, Schleife, 1 m lang und am Ende 0,45 m Radius; im Spiel scale = [12, 12, 12]) und züngelnde Flammen am Boden (impact).'); add = f.phase('cast', 1.05); r = rnd(1)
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
    f = FX('lavaeruption', 'Lavaeruption', 'Fläche', 'Eruption (Ruf, Lavaspur, Glutsaat): der Boden reißt auf und blubbert (cast, Ansage, Radius 1; im Spiel 2,7), dann schießt eine Lavafontäne hoch (impact) und ein Glutsee bleibt stehen (area, Schleife; im Spiel 2,2).'); add = f.phase('cast', 1.2)
    add(risse(11, 5), True, lambda u: {'s': np.array([1, 1, 1]) * (0.1 + 0.9 * out(u / 0.8)), 'r': (0, 0, 0)}); add(welle(1.0, 0.09, LAVA, 0.95), True); add(welle(1.0, 0.16, LAVA, 0.7), True, lambda u: {'s': np.array([1, 1, 1]) * (1 - 0.93 * u)}); add(scheibe(1.0, LAVA, 48, 9, 0.45).r(-90, 0, 0).t(0, 0.015, 0), True, lambda u: {'s': 0.2 + 0.8 * ease(u) + 0.03 * np.sin(u * 45)}); r = rnd(7)
    for k in range(14): x, z = r.uniform(-0.55, 0.55, 2); s0 = r.uniform(0, 0.7); add(brocken(0.07, 2, k + 40, 0.5), False, lambda u, x=x, z=z, s0=s0: {'t': (x, 0.09 * ease((u - s0) / 0.2) - 0.09, z), 's': np.array([1, 0.6, 1]) * (0.1 + 1.3 * ease((u - s0) / 0.2)) * (u < s0 + 0.28)})
    add = f.phase('impact', 1.5)
    for k in range(12): L = r.uniform(1.4, 2.6); add(zunge(L, 0.24, [(0, '#ffc050'), (0.4, '#ff7a1c'), (0.8, '#ea3408'), (1, '#7a1002')], 0.32, k + 150, 16, 5).r(r.uniform(0, 13), k * 22.5, 0).t(0.16 * np.cos(k * 1.2), 0, 0.16 * np.sin(k * 1.2)), True, lambda u, k=k: {'s': np.array([1 + 0.3 * u, 1, 1 + 0.3 * u]) * np.array([1, pop(u, 0.012 * k, 0.15 + 0.012 * k, 0.32, 0.85), 1]), 'r': (0, 70 * u, 0)})
    for k in range(18): an = r.uniform(0, 6.283); v = r.uniform(0.25, 1.0); up = r.uniform(1.2, 2.5); add(brocken(r.uniform(0.035, 0.085), 2, k + 60, 0.5), False, lambda u, an=an, v=v, up=up: {'t': (np.cos(an) * v * u, max(-0.1, 4 * up * u * (0.92 - u)), np.sin(an) * v * u), 'r': (700 * u, 0, 300 * u), 's': 1 - ease((u - 0.8) / 0.15)})
    add(welle(1.0, 0.3), True, lambda u: {'s': (0.1 + 1.0 * out(u / 0.25)) * (1 - ease((u - 0.2) / 0.25))}); funken(add, 34, 2.2, 14, 2.2, 0.13); rauch(add, 8, 0.7, 90, 0.35, 1.4); add = f.phase('area', 2.0, True)
    add(scheibe(1.0, LAVA, 56, 11, 0.95, 0.9, 0.12, 4).r(-90, 0, 0).t(0, 0.02, 0), True, lambda u: {'s': np.array([1, 1, 1]) * (1 + 0.025 * np.sin(12.566 * u))}); add(risse(9, 9, 0.8, 0.98), True, lambda u: {'r': (0, 0, 0), 's': np.array([1, 1, 1]) * (1 + 0.02 * np.sin(6.283 * u))})
    for k in range(14): x, z = np.cos(k * 2.4) * 0.8 * np.sqrt((k + 0.5) / 14), np.sin(k * 2.4) * 0.8 * np.sqrt((k + 0.5) / 14); add(zunge(0.42, 0.1, seed=k + 200, nu=14, nv=5), True, lambda u, x=x, z=z, k=k: (lambda v: {'t': (x, 0.01, z), 's': np.array([1, 1, 1]) * (np.sin(np.pi * v) + 1e-3), 'r': (0, 120 * v, 0)})((u + k * 0.618) % 1))
    return f


@fx
def hoellenmeteor():
    f = FX('hoellenmeteor', 'Höllenmeteor', 'Geschoss', 'Meteorregen in der letzten Stufe: Ansage mit zusammenlaufendem Glutring (area, Radius 1; im Spiel 3), der brennende Fels mit Feuerschweif (flight, fällt nach -Z, also dir nach unten) und der Einschlag (impact).'); add = f.phase('area', 1.2)
    add(welle(1.0, 0.08, LAVA, 1.0), True); add(scheibe(1.0, LAVA, 48, 9, 0.35).r(-90, 0, 0).t(0, 0.015, 0), True, lambda u: {'s': 0.4 + 0.6 * u + 0.03 * np.sin(u * 40)})
    for k in range(3): add(welle(1.0, 0.12, LAVA, 0.75), True, lambda u, k=k: (lambda v: {'s': np.array([1, 1, 1]) * (1.0 - 0.95 * ease(v)) * (v > 0)})(np.clip(u * 1.6 - 0.3 * k, 0, 1)))
    for k in range(12): an = k / 12 * 360; add(zunge(0.3, 0.05, LAVA, 0.95, 5, 12, 5, 1, 0.0).r(-90, 0, 0).t(0, 0.03, 0.98).r(0, an, 0), True, lambda u: {'r': (0, 60 * u, 0), 's': np.array([1, 1, 1]) * (1 + 0.04 * np.sin(u * 40))})
    add = f.phase('flight', 0.6, True); add(brocken(0.62, 4, 21, 0.8, 0.22), False, lambda u: {'r': (0, 0, 360 * u)}); add(puff(1.15, a=0.5, seed=8, n=40, rings=9), True, lambda u: {'s': 1 + 0.06 * np.sin(12.566 * u), 'r': (0, 0, -360 * u)})
    for k in range(11): add(zunge(3.4 - 0.5 * (k % 4), 0.48, seed=k + 230, nu=20, nv=5, bend=0.09).r(90, 0, 0).t(0.36 * np.cos(k * 0.571), 0.36 * np.sin(k * 0.571), -0.3), True, lambda u, k=k: {'r': (0, 0, 360 * u * (1 if k % 2 else -1)), 's': np.array([1, 1, 1 + 0.1 * np.sin(12.566 * u + k)])})
    for k in range(20): o = (k * 0.618) % 1; a = k * 2.4; add(funke(0.3, 0.03).r(90, 0, 0), True, lambda u, o=o, a=a: (lambda v: {'t': (np.cos(a) * 0.5 * (1 + v), np.sin(a) * 0.5 * (1 + v), 3.5 * v), 's': 1.3 * (1 - v) + 1e-3})((u + o) % 1))
    add = f.phase('impact', 1.6); r = rnd(17); add(puff(1.0, a=0.55, seed=19, n=44, rings=10), True, lambda u: {'t': (0, 0.2, 0), 's': (0.15 + 1.0 * out(u / 0.18)) * (1 - ease((u - 0.15) / 0.3)), 'r': (0, 60 * u, 0)}); add(welle(1.0, 0.36), True, lambda u: {'s': (0.1 + 1.05 * out(u / 0.28)) * (1 - ease((u - 0.24) / 0.22))}); add(risse(14, 12), True, lambda u: {'s': np.array([1, 1, 1]) * out(u / 0.12), 't': (0, -0.05 * ease((u - 0.8) / 0.2), 0)}); add(scheibe(0.8, LAVA, 44, 9, 0.6).r(-90, 0, 0).t(0, 0.02, 0), True, lambda u: {'s': pop(u, 0, 0.1, 0.5, 1.0)})
    for k in range(18): add(zunge(1.15, 0.2, seed=k + 260, nu=14, nv=5).r(r.uniform(0, 65), k * 20, 0), True, lambda u, k=k: {'s': pop(u, 0.008 * k, 0.12, 0.2, 0.5 + 0.01 * k)})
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


# ================================================================ Weitere Angriffe der ersten Form
def feder(L=1.0, w=0.12, seed=1, glut=0.0, n=16, m=7, curve=0.12):
    """Glutfeder entlang +Y: Schaft, geschlitzte Fahne, helle Spitze."""
    rng = np.random.default_rng(seed); u = np.linspace(0, 1, n); v = np.linspace(-1, 1, m); wid = w * np.sin(np.pi * np.clip(0.08 + 0.92 * u, 0, 1) ** 1.2) ** 0.75 + 0.004; fr = 1 + 0.12 * np.where(np.arange(n) % 2, 1, -1); bow = curve * L * u ** 2 * rng.choice([-1, 1])
    V = np.array([[wid[i] * q * (fr[i] if abs(q) > 0.9 else 1), L * u[i] - 0.25 * wid[i] * abs(q), bow[i] - 0.25 * wid[i] * abs(q) ** 1.5] for i in range(n) for q in v]); uu = np.repeat(u, m); av = np.tile(np.abs(v), n)
    c = ramp(np.clip(uu * 0.9 + 0.12 * av + glut, 0, 1), [(0, '#8a1a06'), (0.35, '#e8500c'), (0.7, '#ffb02a'), (1, '#fff4c4')]); k = np.exp(-(av / 0.14) ** 2)[:, None] * 0.8; return Netz(V, gridF(n, m), c * (1 - k) + hexc('#ffe9a8') * k)


def band(turns=1.5, h=2.0, r0=0.3, r1=1.0, w=0.12, st=FIRE, a=0.6, ph=0.0, n=70, m=6, y0=0.0):
    """Aufsteigendes Flammenband auf einer Spirale."""
    t = np.linspace(0, 1, n); q = np.linspace(-1, 1, m); an = 2 * np.pi * turns * t + ph; r = r0 + (r1 - r0) * t; V = np.array([[r[i] * np.cos(an[i]), y0 + h * t[i] + w * k * (0.4 + t[i]), r[i] * np.sin(an[i])] for i in range(n) for k in q]); vv = np.tile(np.abs(q), n); tt = np.repeat(t, m)
    return Netz(V, gridF(n, m), ramp(np.clip(vv * 0.6 + tt * 0.4, 0, 1), st), a * (1 - vv ** 2) * np.minimum(1, tt * 8) * np.minimum(1, (1 - tt) * 5))


@fx
def schwanzfeger():
    f = FX('schwanzfeger', 'Schwanzfeger', 'Fläche', 'Schwanzfeger beider Formen: der Schwanz fegt einmal rundherum (area, Radius 1; im Spiel etwa 7), Glutbogen, Funken und Staub laufen mit; dazu der Treffer (impact).'); add = f.phase('area', 0.75); r = rnd(41)
    for k in range(5):
        n = 80; ph = np.linspace(0, np.radians(150 - 14 * k), n); q = np.linspace(-1, 1, 7); R = 0.96 - 0.13 * k; w = (0.055 - 0.004 * k) * np.linspace(0.05, 1, n) ** 0.7; y = 0.06 + 0.045 * k; V = np.array([[np.sin(-p) * (R + w[i] * c), y + w[i] * c * 0.7, -np.cos(p) * (R + w[i] * c)] for i, p in enumerate(ph) for c in q]); vv = np.tile(np.abs(q), n); uu = np.repeat(np.linspace(0, 1, n), 7)
        add(Netz(V, gridF(n, 7), ramp(np.clip(vv * 0.6 + (1 - uu) * 0.5, 0, 1), FIRE), 0.8 * (1 - vv ** 2) * uu ** 1.4), True, lambda u, k=k: {'r': (0, 60 - 430 * ease(u / 0.8) + 6 * k, 0), 's': np.array([1, 1, 1]) * pop(u, 0, 0.12, 0.72, 1.0)})
    for k in range(34): a0 = k / 34 * 2 * np.pi; s0 = 0.02 + 0.62 * k / 34; L = r.uniform(0.05, 0.1); up = r.uniform(0.1, 0.4); add(funke(L, L * 0.13).r(0, 0, 60).r(0, -np.degrees(a0), 0), True, lambda u, a0=a0, s0=s0, up=up: {'t': (np.sin(a0) * (0.85 + 0.4 * max(0, u - s0)), 0.05 + up * max(0, u - s0) * 1.5 - 1.2 * max(0, u - s0) ** 2, -np.cos(a0) * (0.85 + 0.4 * max(0, u - s0))), 's': pop(u, s0, s0 + 0.06, s0 + 0.18, s0 + 0.4)})
    for k in range(16): a0 = k / 16 * 2 * np.pi; s0 = 0.6 * k / 16; add(puff(0.17, [(0, '#8a5a44'), (1, '#33201a')], 0.3, k, 16, 5), True, lambda u, a0=a0, s0=s0: {'t': (np.sin(a0) * 0.85, 0.07 + 0.2 * max(0, u - s0), -np.cos(a0) * 0.85), 's': (0.4 + 1.4 * max(0, u - s0)) * pop(u, s0, s0 + 0.08, s0 + 0.2, s0 + 0.4)})
    add = f.phase('impact', 0.5); add(puff(0.7, a=0.5, seed=4, n=30, rings=8), True, lambda u: {'s': (0.3 + 1.0 * out(u * 1.8)) * (1 - ease((u - 0.3) / 0.45))}); funken(add, 20, 1.1, 43, 0.5); return f


@fx
def fluegelsturm():
    f = FX('fluegelsturm', 'Flügelsturm', 'Kegel', 'Flügelsturm und Federhagel: Druckwelle der Schwingen nach -Z (area, einmalig, 1 m lang, am Ende 0,6 m breit; im Spiel scale = [12, 12, 12]) mit Glutfetzen, Windschlieren und rollendem Staub.'); add = f.phase('area', 1.0); r = rnd(51)
    for k in range(3):
        n, m = 48, 8; ph = np.linspace(-0.62, 0.62, n); q = np.linspace(0, 1, m); V = np.array([[np.sin(p) * (0.9 + 0.1 * c), 0.02 + 0.32 * np.sin(np.pi * c) * np.cos(p * 1.8), -np.cos(p) * (0.9 + 0.1 * c)] for c in q for p in ph]); t = np.repeat(q, n); e = np.tile(np.abs(ph) / 0.62, m)
        add(Netz(V, gridF(m, n), ramp(1 - t * 0.8, [(0, '#ffe2a8'), (0.4, '#ff9a3a'), (1, '#a83a12')]), 0.38 * np.sin(np.pi * t) * (1 - e ** 4)), True, lambda u, k=k: (lambda v: {'s': np.array([1, 1, 1]) * (0.08 + 1.0 * out(v)) * (v > 0) * (1 - ease((v - 0.55) / 0.45)) + 1e-3})(np.clip((u - 0.12 * k) / 0.7, 0, 1)))
    for k in range(40):
        an = r.uniform(-0.55, 0.55); y = r.uniform(0.02, 0.3); s0 = r.uniform(0, 0.4); L = r.uniform(0.12, 0.26); add(zunge(L, 0.007, [(0, '#fff0d0'), (1, '#e08a4a')], 0.6, k, 10, 3, 2, 0.05).r(-90, 0, 0).r(0, -np.degrees(an), 0), True, lambda u, an=an, y=y, s0=s0: (lambda v: {'t': (np.sin(an) * 1.0 * out(v), y * (0.4 + v), -np.cos(an) * 1.0 * out(v)), 's': pop(v, 0, 0.15, 0.5, 1.0) + 1e-3})(np.clip((u - s0) / 0.55, 0, 1)))
    for k in range(26): an = r.uniform(-0.5, 0.5); s0 = r.uniform(0, 0.35); y = r.uniform(0.03, 0.26); add(brocken(r.uniform(0.006, 0.014), 2, k, 0.8), False, lambda u, an=an, y=y, s0=s0: (lambda v: {'t': (np.sin(an) * 0.95 * v, y + 0.15 * v - 0.3 * v * v, -np.cos(an) * 0.95 * v), 'r': (700 * v, 300 * v, 0), 's': pop(v, 0, 0.1, 0.8, 1.0) + 1e-3})(np.clip((u - s0) / 0.6, 0, 1)))
    for k in range(14): an = -0.55 + 1.1 * k / 13; add(puff(0.12, [(0, '#8a5a44'), (1, '#33201a')], 0.3, k + 9, 16, 5), True, lambda u, an=an: {'t': (np.sin(an) * 0.9 * out(u), 0.05 + 0.05 * u, -np.cos(an) * 0.9 * out(u)), 's': (0.4 + 1.3 * u) * (1 - ease((u - 0.5) / 0.5)), 'r': (-300 * u, 0, 0)})
    return f


@fx
def erdriss():
    f = FX('erdriss', 'Erdriss', 'Linie', 'Lavaspur: vom Aufstampfen läuft ein Riss nach -Z (area, einmalig, 1 m lang, 0,16 m breit; im Spiel scale = [14, 14, 14] oder mehrere Risse im Fächer), Basaltzacken brechen auf, Lava schießt hoch.'); add = f.phase('area', 1.9); r = rnd(61); zv = lambda z: 0.02 + 0.34 * z
    for s_ in (0.0, 0.33, 0.66):
        n = 24; t = np.linspace(0, 1, n); q = np.linspace(-1, 1, 5); x = 0.018 * np.cumsum(rnd(int(62 + s_ * 9)).normal(0, 0.35, n)); x -= np.linspace(x[0], x[-1], n); w = 0.022 * np.sin(np.pi * np.clip(t * 0.9 + 0.05, 0, 1)) + 0.004; V = np.array([[x[i] + w[i] * c, 0.004, -(s_ + 0.36 * t[i])] for i in range(n) for c in q]); vv = np.tile(np.abs(q), n)
        add(Netz(V, gridF(n, 5), ramp(vv * 0.9, LAVA), 1 - vv ** 2), True, lambda u, s_=s_: {'s': np.array([ease((u - zv(s_)) / 0.08) * (1 - ease((u - 0.72) / 0.28)) + 1e-3, 1, 1])})
    for k in range(44):
        z = (k + 0.5) / 44; x = r.choice([-1, 1]) * r.uniform(0.02, 0.065); h = r.uniform(0.05, 0.12) * (0.7 + 0.5 * z); add(zacke(h, h * 0.23, k + 3, 10, 8).r(r.uniform(-16, 16), r.uniform(0, 360), -x * 320), False, lambda u, z=z, x=x, h=h: {'t': (x, -0.01 - h * 1.3 * (1 - out((u - zv(z)) / 0.05)) - h * 1.4 * ease((u - 0.74) / 0.24), -z)})
    for k in range(18): z = (k + 0.5) / 18; L = r.uniform(0.12, 0.24); add(zunge(L, 0.032, FIRE, 0.5, k + 70, 16, 5), True, lambda u, z=z: {'t': (0, 0, -z), 's': np.array([1, pop(u, zv(z), zv(z) + 0.07, zv(z) + 0.14, zv(z) + 0.45), 1]) + 1e-3, 'r': (0, 90 * u, 0)})
    for k in range(36): z = r.uniform(0, 1); an = r.uniform(0, 6.283); v = r.uniform(0.03, 0.12); up = r.uniform(0.15, 0.4); m = brocken(r.uniform(0.005, 0.012), 2, k, 0.9) if k % 3 else funke(0.03, 0.004); add(m, k % 3 == 0, lambda u, z=z, an=an, v=v, up=up: (lambda w: {'t': (np.cos(an) * v * w, up * 4 * w * (0.85 - w) * (w > 0), -z + np.sin(an) * v * w), 'r': (600 * w, 0, 200 * w), 's': pop(w, 0, 0.06, 0.65, 0.9) + 1e-3})(np.clip((u - zv(z)) / 0.5, 0, 1)))
    for k in range(10): z = (k + 0.5) / 10; add(puff(0.09, [(0, '#7a4a38'), (1, '#2a1a18')], 0.28, k + 5, 16, 5), True, lambda u, z=z: {'t': (0.0, 0.03 + 0.12 * max(0, u - zv(z)), -z), 's': (0.4 + 1.6 * max(0, u - zv(z))) * pop(u, zv(z), zv(z) + 0.08, zv(z) + 0.25, zv(z) + 0.6) + 1e-3})
    return f


@fx
def glutspur():
    f = FX('glutspur', 'Glutspur', 'Spur', 'Sturmlauf: Bugwelle aus Feuer vor den Hörnern (cast als Schleife, nach -Z, mit follow mitführen) und brennende Fußspuren hinter dem Sturmangriff (area, Schleife, Radius 1).'); add = f.phase('cast', 0.6, True); r = rnd(71)
    for k in range(4):
        n, m = 40, 8; ph = np.linspace(-1.15, 1.15, n); q = np.linspace(0, 1, m); V = np.array([[np.sin(p) * (0.75 + 0.55 * c), 0.35 + (0.55 * np.cos(p * 0.9)) * (c - 0.5), -np.cos(p) * (0.95 - 0.75 * c) + 0.35 * c] for c in q for p in ph]); t = np.repeat(q, n); e = np.tile(np.abs(ph) / 1.15, m)
        add(Netz(V, gridF(m, n), ramp(np.clip(t * 0.8 + e * 0.3, 0, 1), FIRE), 0.42 * (1 - t) ** 0.8 * np.minimum(1, t * 7) * (1 - e ** 3)), True, lambda u, k=k: {'s': np.array([1, 1, 1]) * (0.85 + 0.2 * np.sin(6.283 * (u + k / 4))), 'r': (0, 0, 30 * (k - 1.5) + 8 * np.sin(6.283 * u + k))})
    for k in range(24): o = k / 24; an = k * 2.4; add(funke(0.22, 0.02).r(90, 0, 0), True, lambda u, o=o, an=an: (lambda v: {'t': (np.cos(an) * (0.4 + 0.9 * v), 0.35 + np.sin(an) * (0.35 + 0.3 * v), -0.7 + 3.2 * v), 's': 1.2 * (1 - v) * min(1, v * 8) + 1e-3})((u + o) % 1))
    add = f.phase('area', 1.2, True); add(scheibe(1.0, LAVA, 40, 8, 0.55, 1.1, 0.3, 7).r(-90, 0, 0).t(0, 0.015, 0), True, lambda u: {'s': np.array([1, 1, 1]) * (1 + 0.03 * np.sin(6.283 * u))})
    for k in range(18): R = 0.82 * np.sqrt((k + 0.5) / 18); an = k * 2.4; add(zunge(0.7 - 0.3 * R, 0.15, FIRE, 0.45, k + 400, 16, 5), True, lambda u, R=R, an=an, k=k: (lambda v: {'t': (np.cos(an) * R, 0, np.sin(an) * R), 's': np.array([1, 1, 1]) * (np.sin(np.pi * v) + 1e-3), 'r': (0, 90 * v, 0)})((u + k * 0.618) % 1))
    return f


# ================================================================ Wiedergeburt
@fx
def wiedergeburt():
    f = FX('wiedergeburt', 'Wiedergeburt', 'Formwechsel', 'Zwischen den beiden Formen: der sterbende Körper verglüht, Asche und Funken werden angesaugt (cast, 3 s), eine Hülle aus Magma schließt sich und pulsiert (area, Schleife, Radius 1; im Spiel etwa 3,4) und sprengt auf: Splitter, Lichtsäule, Flügel aus Feuer, wirbelnde Glutfedern (impact, 2,8 s).')
    add = f.phase('cast', 3.0); r = rnd(81); add(risse(15, 21, 1.0, 1.15), True, lambda u: {'s': np.array([1, 1, 1]) * (0.1 + 0.9 * out(u / 0.5)), 't': (0, 0, 0)}); add(scheibe(1.1, LAVA, 56, 10, 0.5).r(-90, 0, 0).t(0, 0.015, 0), True, lambda u: {'s': ease(u / 0.7) + 0.03 * np.sin(u * 60)})
    for k in range(6): add(band(1.4, 0.9, 1.15, 0.25, 0.09, FIRE, 0.55, k * 1.047), True, lambda u, k=k: {'r': (0, -500 * u, 0), 's': np.array([1, ease((u - 0.1 - 0.05 * k) / 0.5), 1]) + 1e-3})
    for k in range(70):
        an = r.uniform(0, 6.283); s0 = r.uniform(0, 0.72); R = r.uniform(1.2, 2.2); h = r.uniform(0.1, 1.2); m = funke(0.1, 0.012) if k % 2 else feder(0.12, 0.02, k, 0, 7, 3); add(m, k % 2 == 1, lambda u, an=an, s0=s0, R=R, h=h: (lambda v: {'t': (np.cos(an + 3.5 * v) * R * (1 - ease(v)) , h * (1 - v) + 0.4 * v + 0.3 * np.sin(np.pi * v), np.sin(an + 3.5 * v) * R * (1 - ease(v))), 'r': (300 * v, 500 * v, 0), 's': pop(v, 0, 0.12, 0.75, 1.0) + 1e-3})(np.clip((u - s0) / 0.28, 0, 1)))
    for k in range(26): an = k * 2.4; R = 0.75 * np.sqrt((k + 0.5) / 26); add(zunge(0.55, 0.12, FIRE, 0.45, k + 430, 16, 5), True, lambda u, an=an, R=R, k=k: {'t': (np.cos(an) * R, 0, np.sin(an) * R), 's': np.array([1, 1 + 0.25 * np.sin(u * 60 + k), 1]) * ease((u - 0.02 * (k % 9)) / 0.35) * (0.6 + 0.8 * u), 'r': (0, 200 * u, 0)})
    def schale(sub):
        V, F = kugel(sub); f1, f2, _ = worley(V * 1.0 + 3.1, 0.52, 9); g1, g2, _ = worley(V * 2.3, 0.5, 4); cr = np.clip((f2 - f1) / 0.11, 0, 1); P = V * (1 + 0.05 * (1 - f1 / 0.5) - 0.07 * (1 - cr) + 0.03 * (g2 - g1))[:, None] * [0.82, 1.0, 0.82]; P[:, 1] = P[:, 1] * 0.98 + 0.86; sh = 0.6 + 0.4 * np.clip(vnormals(P, F) @ [0.3, 0.85, 0.42], -0.4, 1); C = (hexc('#43261c') + (hexc('#7a4430') - hexc('#43261c')) * np.clip((g2 - g1) * 2, 0, 1)[:, None]) * sh[:, None]; kk = ((1 - cr) ** 1.2 * 1.1).clip(0, 1)[:, None]; return Netz(P, F, C * (1 - kk) + ramp(cr * 0.8, LAVA) * kk), V
    ei, _ = schale(5)
    add = f.phase('area', 1.6, True); puls = lambda u: 1 + 0.025 * np.sin(6.283 * u) ** 3 + 0.02 * max(0, np.sin(12.566 * u)) ** 6; add(ei, False, lambda u: {'s': np.array([1, 1, 1]) * puls(u)}); add(puff(1.35, a=0.32, seed=33, n=40, rings=8).t(0, 0.86, 0), True, lambda u: {'s': np.array([1, 1, 1]) * (0.98 + 0.07 * np.sin(12.566 * u))}); add(scheibe(1.4, LAVA, 56, 9, 0.6).r(-90, 0, 0).t(0, 0.015, 0), True); add(risse(13, 25, 0.9, 1.4), True)
    for k in range(5): add(band(1.1, 1.75, 1.02, 0.55, 0.07, FIRE, 0.6, k * 1.257, y0=0.05), True, lambda u, k=k: {'r': (0, 360 * u * (1 if k % 2 else -1), 0)})
    for k in range(30): o = (k * 0.618) % 1; an = k * 2.4; add(funke(0.09, 0.01), True, lambda u, o=o, an=an: (lambda v: {'t': (np.cos(an + v) * (1.0 + 0.2 * v), 2.3 * v, np.sin(an + v) * (1.0 + 0.2 * v)), 's': np.sin(np.pi * v) * 1.2 + 1e-3})((u + o) % 1))
    add = f.phase('impact', 2.8); ek, V = schale(4); P, F = ek.V, ek.F; c = P[F].mean(1); tk = np.argmin(((c[:, None] - (V[::max(1, len(V) // 34)][:34] * [0.82, 1.0, 0.82] + [0, 0.86, 0])[None]) ** 2).sum(2), 1)   # Schale in 34 Splitter teilen
    for k in range(34):
        fs = F[tk == k]
        if not len(fs): continue
        uq, inv = np.unique(fs, return_inverse=True); ctr = P[uq].mean(0); inn = (P[uq] - ctr) * 0.9 - (ctr - [0, 0.86, 0]) * 0.07; nv = len(uq); FF = np.vstack([inv.reshape(-1, 3), inv.reshape(-1, 3)[:, ::-1] + nv]); d = (ctr - [0, 0.7, 0]); d /= np.linalg.norm(d); sp = r.uniform(1.4, 2.8); up = r.uniform(0.6, 1.8); add(Netz(np.vstack([P[uq] - ctr, inn]), FF, np.vstack([ek.C[uq], ramp(np.clip(np.linalg.norm(P[uq] - ctr, axis=1) / 0.3, 0, 1), [(0, '#ffb03a'), (0.5, '#e0560e'), (1, '#5a1c0a')])])), False, lambda u, ctr=ctr, d=d, sp=sp, up=up, k=k: (lambda v: {'t': ctr + d * sp * out(v) + np.array([0, 4 * up * v * (0.6 - v) - 0.0, 0]), 'r': (500 * v, 300 * v * (1 if k % 2 else -1), 0), 's': 1 - ease((u - 0.4) / 0.2) + 1e-4})(np.clip(u / 0.62, 0, 1)))
    add(puff(1.9, a=0.7, seed=36, n=48, rings=10).t(0, 0.9, 0), True, lambda u: {'s': (0.4 + 0.9 * out(u / 0.12)) * (1 - ease((u - 0.1) / 0.25))})
    for k in range(3): add(welle(1.0, 0.3), True, lambda u, k=k: (lambda v: {'s': np.array([1, 2, 1]) * (0.2 + 2.4 * out(v)) * (v > 0) * (1 - ease((v - 0.4) / 0.5)) + 1e-3})(np.clip((u - 0.05 * k) / 0.4, 0, 1)))
    for k in range(9): add(zunge(5.2, 0.42 - 0.02 * k, FIRE, 0.3, k + 460, 34, 7, 3, 0.05), True, lambda u, k=k: {'r': (0, 200 * u + 40 * k, 0), 's': np.array([1, 1, 1]) * np.array([0.5 + 0.9 * (1 - u), pop(u, 0.0, 0.12, 0.35, 0.85), 0.5 + 0.9 * (1 - u)]) + 1e-3, 't': (0.18 * np.cos(k), 0, 0.18 * np.sin(k))})
    for sx in (1, -1):   # Flügel aus Feuer öffnen sich
        for k in range(13): an = 12 + 9.5 * k; L = 2.5 - 0.075 * k; add(zunge(L, 0.24, FIRE, 0.42, k + 480, 26, 7, 2, 0.06).r(0, 0, -sx * an).t(sx * 0.15, 1.1, 0), True, lambda u, sx=sx, k=k: {'r': (0, sx * (55 - 70 * out((u - 0.05) / 0.3)), sx * 30 * (1 - out((u - 0.05) / 0.25))), 's': np.array([1, 1, 1]) * pop(u, 0.03 + 0.008 * k, 0.2 + 0.006 * k, 0.42, 0.75) + 1e-3})
    for k in range(60): an = r.uniform(0, 6.283); s0 = r.uniform(0.02, 0.2); R = r.uniform(0.6, 2.4); h = r.uniform(1.4, 3.6); add(feder(r.uniform(0.2, 0.42), 0.055, k, 0.1, 10, 5), False, lambda u, an=an, s0=s0, R=R, h=h, k=k: (lambda v: {'t': (np.cos(an + 2.2 * v) * R * out(v), 0.6 + h * out(v * 1.6) - 1.7 * v * v, np.sin(an + 2.2 * v) * R * out(v)), 'r': (60 * np.sin(v * 9 + k), 400 * v, 50 * np.cos(v * 7 + k)), 's': pop(v, 0, 0.08, 0.75, 1.0) + 1e-3})(np.clip((u - s0) / 0.8, 0, 1)))
    funken(add, 46, 3.0, 83, 1.6, 0.16, 0.7, 0.7); return f


# ================================================================ Phönix
@fx
def phoenixaura():
    f = FX('phoenixaura', 'Phönixaura', 'Aura', 'Dauerwirkung der zweiten Form (area, Schleife, Radius 1; mit follow an den Rumpf hängen, im Spiel etwa 2,6): züngelnde Flammen, aufsteigende Funken, treibende Glutfedern.'); add = f.phase('area', 2.4, True)
    for k in range(16): o = (k * 0.618) % 1; an = k * 2.4; R = 0.35 + 0.5 * ((k * 7) % 5) / 4; add(zunge(0.75, 0.12, FIRE, 0.28, k + 500, 16, 5), True, lambda u, o=o, an=an, R=R: (lambda v: {'t': (np.cos(an + 1.2 * v) * R, -0.5 + 1.1 * v, np.sin(an + 1.2 * v) * R), 's': np.array([1, 1, 1]) * (np.sin(np.pi * v) + 1e-3), 'r': (0, 120 * v, 0)})((2 * u + o) % 1))
    for k in range(34): o = (k * 0.382) % 1; an = k * 2.1; R = 0.4 + 0.75 * ((k * 5) % 7) / 6; add(funke(0.07, 0.008), True, lambda u, o=o, an=an, R=R: (lambda v: {'t': (np.cos(an + 2 * v) * R, -0.8 + 2.1 * v, np.sin(an + 2 * v) * R), 's': np.sin(np.pi * v) * 1.2 + 1e-3})((2 * u + o) % 1))
    for k in range(9): o = k / 9; an = k * 2.4; add(feder(0.17, 0.03, k, 0.1, 8, 5), False, lambda u, o=o, an=an, k=k: (lambda v: {'t': (np.cos(an + 1.5 * v) * (0.9 + 0.3 * v), 0.5 - 1.5 * v, np.sin(an + 1.5 * v) * (0.9 + 0.3 * v)), 'r': (70 * np.sin(12.566 * v + k), 360 * v, 60 * np.cos(12.566 * v + k)), 's': min(1, v * 6, (1 - v) * 6) + 1e-3})((u + o) % 1))
    return f


@fx
def glutfeder():
    f = FX('glutfeder', 'Glutfeder', 'Geschoss', 'Federhagel aus der Luft: die Schwingen laden sich auf (cast), einzelne brennende Feder (flight, nach -Z) und der Einschlag mit steckender, verglühender Feder (impact).'); add = f.phase('cast', 0.8); r = rnd(91)
    for k in range(18): an = k / 18 * 2 * np.pi; add(feder(0.4, 0.06, k, 0.2, 10, 5).t(0, 0.35, 0).r(0, 0, np.degrees(an)), False, lambda u, k=k: {'r': (0, 0, 160 * ease(u)), 's': pop(u, 0.02 * (k % 6), 0.3 + 0.02 * (k % 6), 0.85, 1.0) + 1e-3})
    add(puff(0.7, a=0.45, seed=12, n=30, rings=8), True, lambda u: {'s': 0.2 + 0.9 * ease(u)}); add = f.phase('flight', 0.4, True); add(feder(0.95, 0.13, 3, 0.05, 22, 9, 0.05).r(-90, 0, 0).t(0, 0, 0.45), False, lambda u: {'r': (0, 0, 360 * u)}); add(puff(0.3, a=0.4, seed=14, n=24, rings=6), True, lambda u: {'t': (0, 0, -0.2)})
    for k in range(6): add(zunge(1.3, 0.12, FIRE, 0.5, k + 520, 20, 5).r(90, 0, 0).t(0.04 * np.cos(k), 0.04 * np.sin(k), 0.0), True, lambda u, k=k: {'r': (0, 0, 360 * u + 60 * k), 's': np.array([1, 1, 1 + 0.12 * np.sin(6.283 * u + k)])})
    for k in range(10): o = k / 10; a = k * 2.4; add(funke(0.1, 0.012).r(90, 0, 0), True, lambda u, o=o, a=a: (lambda v: {'t': (0.12 * np.cos(a) * (1 + v), 0.12 * np.sin(a) * (1 + v), 1.4 * v), 's': 1.2 * (1 - v) + 1e-3})((u + o) % 1))
    add = f.phase('impact', 1.3); add(feder(0.95, 0.13, 3, 0.05, 20, 7, 0.05).r(180, 0, 0).t(0, 0.8, 0).r(14, 0, 8), False, lambda u: {'t': (0, -0.05, 0), 'r': (4 * np.sin(u * 50) * np.exp(-u * 9), 0, 0), 's': np.array([1, 1, 1]) * (1 - ease((u - 0.6) / 0.35)) + 1e-3}); add(puff(0.7, a=0.6, seed=16, n=30, rings=8), True, lambda u: {'s': (0.2 + out(u / 0.18)) * (1 - ease((u - 0.15) / 0.3))}); add(welle(1.0, 0.28), True, lambda u: {'s': (0.1 + 0.9 * out(u / 0.3)) * (1 - ease((u - 0.25) / 0.25))}); add(risse(8, 31, 0.9, 0.7), True, lambda u: {'s': out(u / 0.12) * (1 - ease((u - 0.7) / 0.3)) + 1e-3})
    for k in range(9): add(zunge(0.6, 0.13, FIRE, 0.5, k + 530, 16, 5).r(r.uniform(5, 60), 40 * k, 0), True, lambda u, k=k: {'s': pop(u, 0, 0.12, 0.25, 0.75) + 1e-3})
    funken(add, 20, 1.1, 92, 1.2); return f


@fx
def sturzfeuer():
    f = FX('sturzfeuer', 'Sturzfeuer', 'Fläche', 'Sturzflug des Phönix: Feuerkeil um den Körper (flight, Schleife, nach -Z, mit follow mitführen), Einschlag mit Flammenkrone und Federn (impact, Radius 1; im Spiel etwa 5).'); add = f.phase('flight', 0.5, True); r = rnd(101)
    for k in range(4): n, m = 40, 10; ph = np.linspace(0, 2 * np.pi, n, endpoint=False); q = np.linspace(0, 1, m); V = np.array([[np.cos(p) * (0.08 + 0.95 * c ** 0.65), np.sin(p) * (0.08 + 0.95 * c ** 0.65), -1.1 + 2.6 * c] for c in q for p in ph]); t = np.repeat(q, n); fl = 0.6 + 0.4 * np.sin(np.tile(ph, m) * 7 + 3 * t + k); add(Netz(V, gridF(m, n, True), ramp(t, FIRE), 0.3 * (1 - t) ** 0.9 * np.minimum(1, t * 6 + 0.3) * fl), True, lambda u, k=k: {'r': (0, 0, 360 * u * (1 if k % 2 else -1)), 's': np.array([1, 1, 1]) * (0.8 + 0.1 * k)})
    for k in range(16): a = k * 0.393; add(zunge(2.6, 0.2, FIRE, 0.4, k + 540, 24, 5, 2).r(90, 0, 0).t(0.8 * np.cos(a), 0.8 * np.sin(a), 0.2), True, lambda u, k=k: {'r': (0, 0, 180 * u * 2), 's': np.array([1, 1, 1 + 0.15 * np.sin(12.566 * u + k)])})
    add = f.phase('impact', 1.8); add(puff(1.0, a=0.65, seed=18, n=44, rings=10), True, lambda u: {'t': (0, 0.15, 0), 's': (0.2 + 0.95 * out(u / 0.15)) * (1 - ease((u - 0.12) / 0.3))}); add(risse(16, 41), True, lambda u: {'s': np.array([1, 1, 1]) * out(u / 0.12), 't': (0, -0.05 * ease((u - 0.75) / 0.25), 0)})
    for k in range(2): add(welle(1.0, 0.32), True, lambda u, k=k: (lambda v: {'s': np.array([1, 1.5, 1]) * (0.1 + 1.05 * out(v)) * (v > 0) * (1 - ease((v - 0.5) / 0.4)) + 1e-3})(np.clip((u - 0.07 * k) / 0.4, 0, 1)))
    for k in range(40): an = k / 40 * 2 * np.pi; L = 0.34 + 0.2 * ((k * 7) % 5) / 4; add(zunge(L, 0.09, FIRE, 0.5, k + 560, 16, 5).r(0, 0, -16).r(0, -np.degrees(an), 0), True, lambda u, an=an, k=k: {'t': (np.cos(an) * (0.15 + 0.75 * out(u / 0.3)), 0, np.sin(an) * (0.15 + 0.75 * out(u / 0.3))), 's': np.array([1, 1 + 0.2 * np.sin(u * 45 + k), 1]) * pop(u, 0, 0.14, 0.4, 0.9) + 1e-3})
    for k in range(26): an = r.uniform(0, 6.283); R = r.uniform(0.3, 1.2); h = r.uniform(0.5, 1.2); add(feder(r.uniform(0.09, 0.17), 0.026, k, 0.1, 9, 5), False, lambda u, an=an, R=R, h=h, k=k: {'t': (np.cos(an + u) * R * out(u), max(0.01, h * out(u * 1.8) - 1.15 * h * u * u), np.sin(an + u) * R * out(u)), 'r': (70 * np.sin(u * 9 + k), 400 * u, 60 * np.cos(u * 8 + k)), 's': pop(u, 0, 0.05, 0.75, 1.0) + 1e-3})
    funken(add, 30, 1.4, 103, 1.4, 0.1); return f


@fx
def feuerkranz():
    f = FX('feuerkranz', 'Feuerkranz', 'Fläche', 'Flammenring, der sich vom Phönix weg ausbreitet und übersprungen werden kann (area, einmalig 1,6 s, Radius wächst gleichmäßig von 0 auf 1; im Spiel life = Laufzeit). Als Geschosskranz: einzelnes Ringsegment (flight, nach -Z, 1 m breit).'); add = f.phase('area', 1.6)
    for k in range(3): add(welle(1.0, 0.12, FIRE, 0.9, 120, 8, 0.01), True, lambda u, k=k: {'s': np.array([1, 1.6, 1]) * max(1e-3, u - 0.02 * k) * min(1, (1 - u) * 9 + 0.05)})
    for k in range(72): an = k / 72 * 2 * np.pi; L = 0.075 + 0.035 * ((k * 11) % 7) / 6; add(zunge(L, 0.03, FIRE, 0.6, k + 600, 12, 5, 3, 0.25), True, lambda u, an=an, k=k: {'t': (np.cos(an) * u * 0.97, 0, np.sin(an) * u * 0.97), 's': np.array([1, 1 + 0.25 * np.sin(u * 70 + k * 2), 1]) * min(1, u * 9) * min(1, (1 - u) * 7) * (0.5 + 0.7 * u) + 1e-3, 'r': (0, 300 * u, 0)})
    add = f.phase('flight', 0.5, True)
    for k in range(13): x = (k - 6) / 12; add(zunge(0.5 - 0.35 * abs(x), 0.1, FIRE, 0.55, k + 700, 16, 5).r(35, 0, 0), True, lambda u, x=x, k=k: {'t': (x, -0.25, 0.2 * x * x), 's': np.array([1, 1 + 0.2 * np.sin(12.566 * u + k), 1])})
    n, m = 30, 7; x = np.linspace(-0.55, 0.55, n); q = np.linspace(-1, 1, m); V = np.array([[a, 0.05 * c, 0.25 * a * a + 0.1 * c] for a in x for c in q]); add(Netz(V, gridF(n, m), ramp(np.tile(np.abs(q), n) * 0.7, FIRE), (1 - np.tile(np.abs(q), n) ** 2) * np.repeat(1 - (np.abs(x) / 0.55) ** 4, m)), True, lambda u: {'t': (0, -0.18, -0.05)}); return f


@fx
def feuerrad():
    f = FX('feuerrad', 'Feuerrad', 'Aura', 'Drehangriff in der Luft: kreisende Flammenklingen (area, Schleife, Radius 1; im Spiel etwa 6, mit follow mitführen).'); add = f.phase('area', 0.6, True)
    for k in range(6):
        n = 60; ph = np.linspace(0, np.radians(100), n); q = np.linspace(-1, 1, 7); w = 0.16 * np.linspace(0.02, 1, n) ** 0.8; R = 0.72 + 0.2 * np.linspace(0, 1, n); V = np.array([[np.cos(p) * (R[i] + w[i] * c), 0.12 * w[i] * c + 0.03 * np.sin(6 * p), np.sin(p) * (R[i] + w[i] * c)] for i, p in enumerate(ph) for c in q]); vv = np.tile(np.abs(q), n); uu = np.repeat(np.linspace(0, 1, n), 7); add(Netz(V, gridF(n, 7), ramp(np.clip(vv * 0.6 + (1 - uu) * 0.5, 0, 1), FIRE), 0.6 * (1 - vv ** 2) * uu ** 1.2), True, lambda u, k=k: {'r': (0, -360 * u + 60 * k, 0), 't': (0, 0.05 * ((k % 3) - 1), 0)})
    for k in range(30): an = k / 30 * 2 * np.pi; add(zunge(0.32, 0.06, FIRE, 0.45, k + 720, 14, 5).r(90, 0, 0).r(0, -np.degrees(an) - 20, 0), True, lambda u, an=an: {'t': (np.cos(an - 6.283 * u) * 0.9, 0, np.sin(an - 6.283 * u) * 0.9), 'r': (0, 360 * u, 0)})
    for k in range(26): o = (k * 0.618) % 1; a = k * 2.4; add(funke(0.08, 0.009).r(0, 0, 90).r(0, -np.degrees(a), 0), True, lambda u, o=o, a=a: (lambda v: {'t': (np.cos(a) * (0.8 + 0.7 * v), 0.1 * np.sin(a * 3), np.sin(a) * (0.8 + 0.7 * v)), 's': 1.2 * np.sin(np.pi * v) + 1e-3})((u + o) % 1))
    return f


@fx
def feuertornado():
    f = FX('feuertornado', 'Feuertornado', 'Fläche', 'Wandernde Feuersäule (area, Schleife, Radius 1, Höhe 4,5; im Spiel etwa 1,6) mit Ansagekreis (cast) und Verpuffen (impact).'); add = f.phase('cast', 1.0); add(welle(1.0, 0.1, LAVA, 0.95), True)
    for k in range(3): add(band(0.9, 0.12, 0.2, 1.0, 0.07, LAVA, 0.7, k * 2.09, 60, 5), True, lambda u: {'r': (0, -400 * u, 0), 's': np.array([1, 1, 1]) * ease(u * 2) + 1e-3})
    add = f.phase('area', 1.0, True); r = rnd(111)
    for k in range(8): add(band(2.0, 4.4, 0.3, 1.05, 0.34, FIRE, 0.36, k * 0.785, 90, 7), True, lambda u, k=k: {'r': (0, -360 * u, 0), 's': np.array([1, 1, 1]) * (1 + 0.05 * np.sin(6.283 * u + k))})
    for k in range(5): add(band(1.3, 4.0, 0.15, 0.55, 0.3, [(0, '#fff0b8'), (0.5, '#ffb030'), (1, '#ff5a10')], 0.3, k * 1.257, 60, 7), True, lambda u, k=k: {'r': (0, -720 * u, 0)})
    for k in range(20): o = (k * 0.618) % 1; a0 = k * 2.4; m = brocken(0.05, 2, k, 0.9) if k % 3 else feder(0.3, 0.05, k, 0.1, 9, 5); add(m, False, lambda u, o=o, a0=a0: (lambda v: {'t': (np.cos(a0 - 12.566 * v) * (0.4 + 0.75 * v), 4.3 * v, np.sin(a0 - 12.566 * v) * (0.4 + 0.75 * v)), 'r': (700 * v, 360 * v, 0), 's': min(1, v * 8, (1 - v) * 8) + 1e-3})((u + o) % 1))
    for k in range(14): an = k / 14 * 2 * np.pi; add(zunge(0.7, 0.16, FIRE, 0.4, k + 760, 16, 5), True, lambda u, an=an, k=k: {'t': (np.cos(an - 6.283 * u) * 0.65, 0, np.sin(an - 6.283 * u) * 0.65), 's': np.array([1, 1 + 0.2 * np.sin(12.566 * u + k), 1])})
    add(scheibe(1.2, LAVA, 40, 8, 0.6).r(-90, 0, 0).t(0, 0.015, 0), True); add = f.phase('impact', 0.9)
    for k in range(6): add(band(1.5, 3.8, 0.4, 1.3, 0.3, FIRE, 0.4, k * 1.047, 70, 6), True, lambda u: {'r': (0, -300 * u, 0), 's': np.array([1 + 1.2 * u, 1 - 0.6 * u, 1 + 1.2 * u]) * (1 - ease(u)) + 1e-3})
    funken(add, 26, 1.8, 113, 2.0, 0.12); return f


@fx
def sonnennova():
    f = FX('sonnennova', 'Sonnennova', 'Fläche', 'Stärkster Angriff des Phönix: Licht und Feuer werden zur Sonne verdichtet (cast, 1,6 s, um den Körper), Sonnenrad als Warnung am Boden (area, Schleife, Radius 1; im Spiel 14) mit grün leuchtender sicherer Mitte (Radius 0,329, im Spiel 4,6) und die Explosion (impact, Radius 1).'); add = f.phase('cast', 1.6); r = rnd(121)
    V, F = kugel(4); n1 = sum(np.sin(V @ d * w + p) for d, w, p in (([1, .3, .2], 9, 0), ([.2, 1, .4], 11, 2), ([.5, .2, 1], 13, 4))) / 3; sonne = Netz(V * (1 + 0.03 * n1)[:, None], F, ramp(np.clip(0.42 - 0.35 * n1, 0, 1), [(0, '#fff6d0'), (0.35, '#ffd050'), (0.7, '#ff8a1c'), (1, '#e03c08')])); add(Netz(sonne.V * 0.42, F, sonne.C), False, lambda u: {'s': np.array([1, 1, 1]) * (ease((u - 0.1) / 0.9) * (1 + 0.04 * np.sin(u * 60))) + 1e-3, 'r': (40 * u, 200 * u, 0)}); add(puff(1.1, a=0.6, seed=22, n=44, rings=9), True, lambda u: {'s': 0.15 + 0.95 * ease(u) + 0.04 * np.sin(u * 70), 'r': (0, 90 * u, 0)})
    for k in range(48): d = r.normal(size=3); d /= np.linalg.norm(d); s0 = r.uniform(0, 0.65); R = r.uniform(1.6, 3.0); add(zunge(0.55, 0.05, FIRE, 0.7, k + 800, 12, 3, 2, 0.1).r(np.degrees(np.arccos(d[1])), np.degrees(np.arctan2(d[0], d[2])), 0), True, lambda u, d=d, s0=s0, R=R: (lambda v: {'t': d * R * (1 - ease(v)), 's': pop(v, 0, 0.2, 0.7, 1.0) + 1e-3})(np.clip((u - s0) / 0.33, 0, 1)))
    for k in range(4): add(band(1.2, 0.0, 1.5, 0.35, 0.1, FIRE, 0.7, k * 1.571, 60, 6), True, lambda u, k=k: {'r': (90 * (k % 2), -500 * u, 45 * k), 's': np.array([1, 1, 1]) * pop(u, 0, 0.3, 0.85, 1.0) + 1e-3})
    add = f.phase('area', 1.2, True); add(welle(1.0, 0.035, LAVA, 1.0, 128), True); add(scheibe(1.0, LAVA, 72, 8, 0.5, 0.9, 0.0, 1, 0.35).r(-90, 0, 0).t(0, 0.004, 0), True, lambda u: {'s': np.array([1, 1, 1]) * (1 + 0.004 * np.sin(6.283 * u))}); SICHER = [(0, '#f0ffd0'), (0.5, '#9dffb0'), (1, '#2ac070')]; add(welle(0.3286, 0.018, SICHER, 1.0, 72), True); add(scheibe(0.312, SICHER, 40, 6, 0.35, 0.7, 0.0).r(-90, 0, 0).t(0, 0.004, 0), True, lambda u: {'s': np.array([1, 1, 1]) * (0.94 + 0.05 * np.sin(12.566 * u))})
    for k in range(24): an = k * 15; L = 0.33 if k % 2 else 0.24; add(zunge(L, 0.028, LAVA, 0.95, 3, 14, 5, 1, 0.0).r(-90, 0, 0).t(0, 0.008, -0.64).r(0, an, 0), True, lambda u, k=k: {'r': (0, 15 * u, 0), 's': np.array([1, 1, 1])})
    for k in range(3): add(welle(1.0, 0.07, LAVA, 0.7, 110), True, lambda u, k=k: (lambda v: {'s': np.array([1, 1, 1]) * (0.05 + 0.95 * v) * (np.sin(np.pi * v) > 0.03) + 1e-4})((u + k / 3) % 1))
    add = f.phase('impact', 2.4); add(Netz(sonne.V, F, ramp(np.clip(0.3 - 0.3 * n1, 0, 1), FIRE), 0.45), True, lambda u: {'s': np.array([1, 0.62, 1]) * (0.1 + 0.9 * out(u / 0.25)) * (1 - ease((u - 0.2) / 0.2)) + 1e-3, 'r': (0, 100 * u, 0)}); add(puff(1.15, a=0.75, seed=24, n=56, rings=11), True, lambda u: {'s': (0.1 + 1.0 * out(u / 0.16)) * (1 - ease((u - 0.14) / 0.3))})
    for k in range(4): add(welle(1.0, 0.24, FIRE, 0.9, 128, 9), True, lambda u, k=k: (lambda v: {'s': np.array([1, 2.0, 1]) * (0.05 + 1.05 * out(v)) * (v > 0) * (1 - ease((v - 0.45) / 0.45)) + 1e-3})(np.clip((u - 0.045 * k) / 0.45, 0, 1)))
    for k in range(46): an = k / 46 * 2 * np.pi; el = r.uniform(0, 60); add(zunge(r.uniform(0.7, 1.1), 0.075, FIRE, 0.45, k + 860, 20, 5).r(90 - el, 0, 0).r(0, -np.degrees(an), 0), True, lambda u, k=k: {'s': np.array([1, 1, 1]) * pop(u, 0.005 * (k % 8), 0.14, 0.24, 0.62) + 1e-3})
    for k in range(48): an = r.uniform(0, 6.283); R = r.uniform(0.4, 1.15); h = r.uniform(0.25, 0.7); add(feder(r.uniform(0.05, 0.1), 0.015, k, 0.15, 9, 5), False, lambda u, an=an, R=R, h=h, k=k: {'t': (np.cos(an + 0.8 * u) * R * out(u * 1.3), max(0.004, 0.1 + h * out(u * 2) - 1.2 * h * u * u), np.sin(an + 0.8 * u) * R * out(u * 1.3)), 'r': (70 * np.sin(u * 10 + k), 450 * u, 60 * np.cos(u * 9 + k)), 's': pop(u, 0, 0.05, 0.75, 1.0) + 1e-3})
    add(scheibe(1.0, LAVA, 60, 10, 0.55).r(-90, 0, 0).t(0, 0.004, 0), True, lambda u: {'s': pop(u, 0, 0.1, 0.4, 1.0) + 1e-3}); funken(add, 40, 1.4, 123, 1.0, 0.06, 0.6); return f


@fx
def aschetod():
    f = FX('aschetod', 'Letzte Glut', 'Tod', 'Endgültiger Tod des Phönix: Licht bricht aus dem Körper, Federn und Funken steigen auf, Asche rieselt, am Ende bleibt ein verglühender Kreis (impact, 5 s, Radius 1; im Spiel etwa 4).'); add = f.phase('impact', 5.0); r = rnd(131)
    for k in range(14): an = r.uniform(0, 6.283); el = r.uniform(5, 55); s0 = 0.1 + 0.03 * k; add(zunge(2.2, 0.09, [(0, '#fffbe0'), (0.5, '#ffd060'), (1, '#ff8a20')], 0.5, k + 920, 14, 5, 2, 0.0).r(el, np.degrees(an), 0).t(0, 0.2, 0), True, lambda u, s0=s0: {'s': np.array([1, 1, 1]) * pop(u, s0, s0 + 0.06, 0.55, 0.66) + 1e-3, 'r': (0, 25 * u, 0)})
    add(puff(0.95, a=0.6, seed=26, n=40, rings=9).t(0, 0.25, 0), True, lambda u: {'s': pop(u, 0.05, 0.5, 0.58, 0.8) * (1 + 0.05 * np.sin(u * 60)) + 1e-3}); add(puff(1.5, a=0.8, seed=27, n=44, rings=9).t(0, 0.3, 0), True, lambda u: {'s': pop(u, 0.55, 0.6, 0.61, 0.72) + 1e-3}); add(welle(1.0, 0.3), True, lambda u: (lambda v: {'s': np.array([1, 1.5, 1]) * (0.1 + 1.6 * out(v)) * (v > 0) * (1 - ease((v - 0.4) / 0.5)) + 1e-3})(np.clip((u - 0.57) / 0.22, 0, 1)))
    for k in range(70): an = r.uniform(0, 6.283); s0 = r.uniform(0.1, 0.65); R = r.uniform(0.15, 1.0); h = r.uniform(1.2, 2.8); m = feder(r.uniform(0.1, 0.2), 0.03, k, 0.1, 9, 5) if k % 2 else funke(0.09, 0.01); add(m, k % 2 == 0, lambda u, an=an, s0=s0, R=R, h=h, k=k: (lambda v: {'t': (np.cos(an + 2.5 * v) * R * (0.6 + 0.8 * v), 0.1 + h * v, np.sin(an + 2.5 * v) * R * (0.6 + 0.8 * v)), 'r': (50 * np.sin(v * 9 + k), 420 * v, 50 * np.cos(v * 7 + k)), 's': pop(v, 0, 0.12, 0.6, 1.0) + 1e-3})(np.clip((u - s0) / 0.34, 0, 1)))
    for k in range(60): an = r.uniform(0, 6.283); s0 = r.uniform(0.5, 0.72); R = r.uniform(0.1, 1.3); add(Netz([[-1, 0, -.6], [1, 0, -.4], [.7, 0, .8], [-.8, .2, .6]], [(0, 1, 2), (0, 2, 3)], hexc('#5a4a44') * r.uniform(0.6, 1.3)).s(0.014, 0.014, 0.014), False, lambda u, an=an, s0=s0, R=R, k=k: (lambda v: {'t': (np.cos(an) * R + 0.06 * np.sin(v * 8 + k), 1.5 * (1 - v) + 0.01, np.sin(an) * R + 0.06 * np.cos(v * 7 + k)), 'r': (400 * v, 200 * v, 300 * v), 's': pop(v, 0, 0.08, 0.95, 1.0) + 1e-3})(np.clip((u - s0) / 0.28, 0, 1)))
    add(risse(12, 51, 0.9, 0.9), True, lambda u: {'s': np.array([1, 1, 1]) * ease((u - 0.1) / 0.3) * (1 - ease((u - 0.8) / 0.2)) + 1e-3}); add(scheibe(1.0, LAVA, 48, 9, 0.6).r(-90, 0, 0).t(0, 0.012, 0), True, lambda u: {'s': pop(u, 0.1, 0.4, 0.75, 1.0) + 1e-3}); return f


@fx
def phoenixglut():
    f = FX('phoenixglut', 'Phönixglut', 'Geschoss', 'Leichtes Geschoss für viele gleichzeitige Kugeln (Feuerspucke und Feuerkranz, Projektil phglut): glühender Kern mit kurzem Schweif (flight), kleiner Einschlag (impact).'); add = f.phase('flight', 0.4, True); V, F = kugel(1); add(Netz(V * 0.14, F, ramp(np.clip(0.5 + 0.5 * V[:, 2], 0, 1), [(0, '#fff6cc'), (0.6, '#ffc040'), (1, '#ff7a1a')])), False, lambda u: {'r': (0, 0, 360 * u)}); add(puff(0.34, a=0.55, seed=5, n=14, rings=4), True, lambda u: {'s': 1 + 0.08 * np.sin(12.566 * u)})
    for k in range(2): add(zunge(0.85, 0.17, FIRE, 0.7, k + 940, 9, 5, 2).r(90, 0, 0), True, lambda u, k=k: {'r': (0, 0, 360 * u + 90 * k), 's': np.array([1, 1, 1 + 0.12 * np.sin(12.566 * u + k)])})
    add = f.phase('impact', 0.6); add(puff(0.8, a=0.7, seed=6, n=18, rings=5), True, lambda u: {'s': (0.25 + out(u / 0.3)) * (1 - ease((u - 0.25) / 0.5))}); funken(add, 8, 0.9, 7, 0.8, 0.12)
    for k in range(5): add(zunge(0.5, 0.12, FIRE, 0.6, k + 950, 9, 5, 2).r(50, 72 * k, 0), True, lambda u: {'s': pop(u, 0, 0.18, 0.3, 0.85) + 1e-3})
    return f

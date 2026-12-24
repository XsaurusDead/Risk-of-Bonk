"""Modell-Klasse für das Magierschloss: feste Teile, bewegte Teile (Shader-Daten im Kit, Clip „Idle“ in der Einzeldatei),
Lichtpunkte, gebackener Umgebungsschatten und Metallglanz.
extras.mov folgt der Tabelle aus v2/js/rfmove.js:
[Drehung rad/s, Achse x, y, z, Schwingen rad, Schwingen Hz, Heben m, Heben Hz, Skala min, Skala max, Höhe/Breite, Skala Hz, Gleiten m].
Neu ist die Art „tuch“ (hängender Stoff): Gleiten = Weg am Saum in Metern, Schwingen Hz = Tempo, Achse = Richtung."""
import numpy as np
from bau import M, S, MATS, lin, voll, falten
from gltf import GLB, quat_axis, qfix

PFX = 'MO_'; DUR = 12.0; TAU = 2 * np.pi
STOFFE = {
    'atlas':   dict(name='MO_Atlas', tex=True, rough=0.85), 'farbe': dict(name='MO_Farbstoff', tex=True, rough=0.95),
    'flamme':  dict(name='MO_Flamme', emissive=(0.95, 0.40, 0.06), rough=0.6), 'aqua': dict(name='MO_Aqua', emissive=(0.03, 0.26, 0.30), rough=0.3),
    'lila':    dict(name='MO_Lila', emissive=(0.24, 0.07, 0.36), rough=0.3), 'gruen': dict(name='MO_Gruen', emissive=(0.05, 0.30, 0.09), rough=0.3),
    'gluehen': dict(name='MO_Glut', emissive=(0.78, 0.16, 0.03), rough=0.8),
}


def hz(c): return c / DUR


class Motion:
    """Bewegung eines Teils, deckungsgleich mit rfmove.js. Alle Takte sind ganze Zyklen je 12 Sekunden, damit der Clip nahtlos läuft."""
    def __init__(s, kind='starr', spin=0, axis=(0, 1, 0), osc=0, osc_c=0, bob=0, bob_c=0, smin=1, smax=1, sy=1, s_c=0, slide=0, ph=0.0):
        s.kind, s.axis = kind, np.asarray(axis, float) / (np.linalg.norm(axis) or 1); s.spin = spin * TAU / DUR
        s.osc, s.of = np.radians(osc), hz(osc_c); s.bob, s.bf = bob, hz(bob_c); s.smin, s.smax, s.sy, s.sf = smin, smax, sy, hz(s_c); s.slide, s.ph = slide, ph

    def mov(s):
        r = lambda v: round(float(v), 5)
        return [r(s.spin), *(r(x) for x in s.axis), r(s.osc), r(s.of), r(s.bob), r(s.bf), r(s.smin), r(s.smax), r(s.sy), r(s.sf), r(s.slide), r(s.ph)]

    def __call__(s, t):
        k = s.kind; p = s.ph * TAU
        if k in ('dampf', 'funken'):
            f = (t * s.bf + s.ph) % 1.0; q = (s.smax * np.sin(np.pi * f) ** 0.7) if s.smax > 1.2 else (1 - f * 0.92) * min(1, f / 0.08)
            return {'t': np.array([0.06 * np.sin(t * TAU / 4 + p), f * s.bob * 2, 0]), 's': np.full(3, max(0.01, q))}
        if k == 'tropfen':
            f = (t * s.bf + s.ph) % 1.0; return {'t': np.array([0, -s.bob * 2 * f, 0]), 's': np.full(3, max(0.01, 1 - (1 - s.smin) * f))}
        ang = s.spin * t + (s.osc * (1 - np.cos(TAU * s.of * t)) if k == 'blaettern' else s.osc * np.sin(TAU * s.of * t + p))
        sa = (s.smax - s.smin) / 2; pul = (np.sin(TAU * s.sf * t + p) * 0.62 + np.sin(TAU * s.sf * 2 * t + 1.3 + p) * 0.38) if k == 'flackern' else np.sin(TAU * s.sf * t + p); q = 1 + sa * pul
        return {'r': quat_axis(s.axis, ang), 's': np.array([q, 1 + (q - 1) * s.sy, q]), 't': np.array([0, s.bob * np.sin(TAU * s.bf * t + p), 0])}


def dreht(rev=1, axis=(0, 1, 0), **k): return Motion('starr', spin=rev, axis=axis, **k)
def pendelt(grad=4, cyc=3, axis=(0, 0, 1), **k): return Motion('starr', osc=grad, osc_c=cyc, axis=axis, **k)
def schwebt(h=0.05, cyc=2, **k): return Motion('starr', bob=h, bob_c=cyc, **k)
def pulst(a=0.06, cyc=3, sy=1.0, **k): return Motion('starr', smin=1 - a, smax=1 + a, s_c=cyc, sy=sy, **k)
def flackert(a=0.12, cyc=24, **k): return Motion('flackern', smin=1 - a, smax=1 + a, s_c=cyc, sy=1.7, **k)
def dampft(h=0.5, cyc=4, gross=1.6, **k): return Motion('dampf', bob=h / 2, bob_c=cyc, smax=gross, **k)
def funkelt(h=0.4, cyc=6, **k): return Motion('funken', bob=h / 2, bob_c=cyc, smax=1.0, **k)
def blaettert(grad=80, cyc=1, axis=(0, 0, 1), **k): return Motion('blaettern', osc=grad, osc_c=cyc, axis=axis, **k)


class Asset:
    def __init__(s, name, de, gruppe, ersetzt=None, note='', boden=True, wand=False, ao=0.35):
        s.name, s.de, s.gruppe, s.ersetzt, s.note = name, de, gruppe, ersetzt, note; s.boden, s.wand, s.ao = boden, wand, ao
        s.fest = M(); s.teile = []; s.tuecher = []; s.licht = []; s.clips = []

    def __iadd__(s, m): s.fest = s.fest + m; return s
    def teil(s, m, pivot=(0, 0, 0), mo=None, **k): s.teile.append(dict(m=m, pivot=np.asarray(pivot, float), mo=mo, **k)); return s
    def tuch(s, m, weg=0.03, cyc=3, axis=(0, 0, 1), oben=None): s.tuecher.append(dict(m=m, weg=weg, cyc=cyc, axis=np.asarray(axis, float), oben=m.P[:, 1].max() if oben is None else oben)); return s
    def netze(s): return [s.fest] + [p['m'] for p in s.teile] + [w['m'] for w in s.tuecher]
    def ganz(s): return sum(s.netze(), M())
    def tris(s): return sum(m.tris for m in s.netze())
    @property
    def bewegt(s): return bool(s.teile or s.tuecher)
    def arten(s): return sorted({p['mo'].kind for p in s.teile if p['mo']} | ({'tuch'} if s.tuecher else set()) | {c[0] for c in s.clips})

    # -------------------------------------------------------------- Normalen und Umlaufsinn richtigstellen
    def heilen(s):
        """Leere Normalen auffüllen, umgestülpte Teile wenden, einzelne gefaltete Dreiecke mit eigener Normale versehen."""
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
        for m in s.netze():
            if not len(m.F): continue
            def flaeche(): f = np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]]); return f, np.linalg.norm(f, axis=1)
            fn, l = flaeche(); ok = l > 1e-13; m.F, m.K, fn, l = m.F[ok], m.K[ok], fn[ok], l[ok]
            leer = np.linalg.norm(m.N, axis=1) < 0.5
            if leer.any():
                Q = np.zeros_like(m.P)
                for k in range(3): np.add.at(Q, m.F[:, k], fn)
                q = np.linalg.norm(Q, axis=1, keepdims=True); m.N = np.where(leer[:, None], np.where(q > 1e-14, Q / np.maximum(q, 1e-14), [0, 1.0, 0]), m.N)
            d = (fn / l[:, None] * m.N[m.F].sum(1)).sum(1); schlecht = d < -0.3
            if not schlecht.any(): continue
            n = len(m.P); _, kt = connected_components(coo_matrix((np.ones(2 * len(m.F)), (np.r_[m.F[:, 0], m.F[:, 1]], np.r_[m.F[:, 1], m.F[:, 2]])), (n, n)), directed=False); t = kt[m.F[:, 0]]
            ges = np.bincount(t, l); sch = np.bincount(t, l * schlecht, len(ges)); um = (sch > 0.5 * np.maximum(ges, 1e-15))[t]; m.F[um] = m.F[um][:, ::-1]; schlecht = schlecht & ~um | (um & (d > 0.3))
            i = np.flatnonzero(schlecht)
            if len(i):
                fn, l = flaeche(); e = m.F[i].ravel(); m.P = np.vstack([m.P, m.P[e]]); m.U = np.vstack([m.U, m.U[e]]); m.C = np.vstack([m.C, m.C[e]]); m.G = np.r_[m.G, m.G[e]]; m.N = np.vstack([m.N, np.repeat(fn[i] / l[i][:, None], 3, 0)]); m.F[i] = n + np.arange(3 * len(i)).reshape(-1, 3)
        return s

    # -------------------------------------------------------------- Dreiecke an den Spiegelkanten der Textur teilen (sonst verschmiert das Bild zu Strichen)
    def falten(s, spiel=0.12):
        s.fest = falten(s.fest, spiel)
        for p in s.teile + s.tuecher: p['m'] = falten(p['m'], spiel)
        return s

    # -------------------------------------------------------------- Umgebungsschatten und Glanz in die Eckfarben backen
    def backen(s, strahlen=40):
        from embreex import rtcore_scene as rtcs; from embreex.mesh_construction import TriangleMesh
        netze = s.netze(); leucht = {MATS.index(k) for k in ('flamme', 'aqua', 'lila', 'gruen', 'gluehen')}
        lose = {id(p['m']) for p in s.teile if p['mo'] and p['mo'].kind == 'blaettern'}   # Buchseiten: liegen nur in Ruhe auf, werfen und tragen keinen Schatten
        V = [m.P[m.F[~np.isin(m.K, list(leucht))]].reshape(-1, 3, 3) for m in netze if id(m) not in lose]; V = np.concatenate([v for v in V if len(v)]) if any(len(v) for v in V) else np.zeros((0, 3, 3))
        g = np.concatenate([m.P for m in netze]); lo, hi = g.min(0), g.max(0); e = 6 * max(hi - lo); zus = []
        if s.boden: y = lo[1] - 1e-3; zus += [[[-e, y, -e], [-e, y, e], [e, y, e]], [[-e, y, -e], [e, y, e], [e, y, -e]]]
        if s.wand: z = lo[2] - 2e-3; zus += [[[-e, -e, z], [e, -e, z], [e, e, z]], [[-e, -e, z], [e, e, z], [-e, e, z]]]
        V = np.concatenate([V, np.array(zus, float).reshape(-1, 3, 3)]); 
        if not len(V): return s
        sc = rtcs.EmbreeScene(); TriangleMesh(sc, V.astype(np.float32)); r = np.random.default_rng(5); weit = s.ao
        k = np.arange(strahlen) + 0.5; ph = TAU * k * 0.61803398875; z = np.sqrt(1 - k / strahlen * 0.97); st = np.stack([np.cos(ph) * np.sqrt(1 - z * z), np.sin(ph) * np.sqrt(1 - z * z), z], 1)
        for m in netze:
            if not len(m.P): continue
            N = m.N; eps = 1.5e-3 * max(0.3, min(1, weit * 3))
            def frei(O, N):
                a = np.where(np.abs(N[:, :1]) > 0.9, [0, 1.0, 0], [1.0, 0, 0]); X = np.cross(a, N); X /= np.maximum(np.linalg.norm(X, axis=1, keepdims=True), 1e-9); Y = np.cross(N, X); w = r.uniform(0, TAU, len(N)); cw, sw = np.cos(w)[:, None], np.sin(w)[:, None]
                X, Y = X * cw + Y * sw, Y * cw - X * sw; ao = np.zeros(len(N)); O = (O + N * eps).astype(np.float32)
                for d in st:
                    D = (X * d[0] + Y * d[1] + N * d[2]).astype(np.float32); t = sc.run(O, D, query='DISTANCE'); ao += np.where(t > weit, 1.0, np.clip(t / weit, 0, 1) ** 0.8)
                return ao / strahlen
            ao = frei(m.P, N) if id(m) not in lose else np.full(len(m.P), 0.85)
            # große Dreiecke: Liegt die Ecke unter einer Leiste, zählt die Mitte der Fläche (sonst würde die ganze Fläche schwarz)
            E = m.P[m.F]; gross = np.flatnonzero(np.maximum.reduce([np.linalg.norm(E[:, a_] - E[:, b_], axis=1) for a_, b_ in ((0, 1), (1, 2), (2, 0))]) > 0.035)
            if len(gross) and id(m) not in lose:
                Fg = m.F[gross]; Ng = N[Fg].mean(1); Ng /= np.maximum(np.linalg.norm(Ng, axis=1, keepdims=True), 1e-9); q = frei(m.P[Fg].mean(1), Ng); su, an = np.zeros(len(ao)), np.zeros(len(ao))
                for k_ in range(3): np.add.at(su, Fg[:, k_], q); np.add.at(an, Fg[:, k_], 1)
                ao = np.maximum(ao, np.where(an > 0, 0.80 * su / np.maximum(an, 1), 0))
            # gleiche Stelle, gleiche Helligkeit (glättet das Rauschen)
            nk = len(m.P); su, an = ao.copy(), np.ones(nk)
            for i, j in ((0, 1), (1, 2), (2, 0)): np.add.at(su, m.F[:, i], ao[m.F[:, j]]); np.add.at(an, m.F[:, i], 1); np.add.at(su, m.F[:, j], ao[m.F[:, i]]); np.add.at(an, m.F[:, j], 1)
            ao = su / an; ao = np.clip(ao * 1.12, 0, 1)[:, None]; dunkel = lin('#6e4c4c'); gl = np.zeros(nk, bool); gl[m.F[np.isin(m.K, list(leucht))].ravel()] = True
            fak = np.where(gl[:, None], 1.0, dunkel + (1 - dunkel) * ao ** 1.25); m.C = m.C * fak
            G = m.G[:, None]
            if G.any():
                up = N[:, 1:2]; az = np.arctan2(N[:, 0:1], N[:, 2:3]); b = 0.66 + 0.36 * np.clip((up + 0.3) / 1.2, 0, 1) - 0.18 * np.exp(-((up + 0.10) / 0.17) ** 2) + 0.24 * np.cos(az - 0.5) ** 4 * (1 - np.abs(up)); hl = 0
                for h, st_, ex in (((-0.45, 0.62, 0.64), 0.55, 18), ((0.62, 0.45, 0.62), 0.4, 26), ((0.1, 0.5, -0.86), 0.35, 18)): hl = hl + st_ * np.clip(N @ np.array(h), 0, 1)[:, None] ** ex
                m.C = m.C * (1 + G * (b * 1.12 - 1)) + G * hl * (0.35 * lin('#fff0c8') + 0.65 * m.C) * np.maximum(ao, 0.4)
            m.C = np.clip(m.C, 0, 1)
        return s

    # -------------------------------------------------------------- Unsichtbares weglassen (nur in den Spielfassungen)
    def ausmisten(s, strahlen=26):
        """Dreiecke streichen, von denen kein Strahl ins Freie kommt: Böden, Rückseiten an der Wand, Flächen im Inneren."""
        from embreex import rtcore_scene as rtcs; from embreex.mesh_construction import TriangleMesh
        leucht = [MATS.index(k) for k in ('flamme', 'aqua', 'lila', 'gruen', 'gluehen')]; g = np.concatenate([m.P for m in s.netze()]); lo, hi = g.min(0), g.max(0); e = 8 * max(hi - lo); weg = 0
        k = np.arange(strahlen) + 0.5; ph = TAU * k * 0.61803398875; z = np.sqrt(1 - k / strahlen * 0.985); st = np.stack([np.cos(ph) * np.sqrt(1 - z * z), np.sin(ph) * np.sqrt(1 - z * z), z], 1)
        for nr, m in enumerate([s.fest] + [p['m'] for p in s.teile]):
            if not len(m.F): continue
            V = m.P[m.F[~np.isin(m.K, leucht)]].reshape(-1, 3, 3); zus = []
            if nr == 0 and s.boden: y = lo[1] - 1e-3; zus += [[[-e, y, -e], [-e, y, e], [e, y, e]], [[-e, y, -e], [e, y, e], [e, y, -e]]]
            if nr == 0 and s.wand: w = lo[2] - 2e-3; zus += [[[-e, -e, w], [e, -e, w], [e, e, w]], [[-e, -e, w], [e, e, w], [-e, e, w]]]
            V = np.concatenate([V, np.array(zus, float).reshape(-1, 3, 3)])
            if not len(V): continue
            sc = rtcs.EmbreeScene(); TriangleMesh(sc, V.astype(np.float32)); E = m.P[m.F]; fn = np.cross(E[:, 1] - E[:, 0], E[:, 2] - E[:, 0]); l = np.linalg.norm(fn, axis=1); ok = l > 1e-14; N = fn / np.maximum(l, 1e-14)[:, None]
            a_ = np.where(np.abs(N[:, :1]) > 0.9, [0, 1.0, 0], [1.0, 0, 0]); X = np.cross(a_, N); X /= np.maximum(np.linalg.norm(X, axis=1, keepdims=True), 1e-9); Y = np.cross(N, X); offen = ~ok | np.isin(m.K, leucht)
            lang = np.maximum.reduce([np.linalg.norm(E[:, i] - E[:, j], axis=1) for i, j in ((0, 1), (1, 2), (2, 0))]); teil = 9
            bary = [(1 / 3, 1 / 3)] + [(u, v) for u, v in ((0.94, 0.03), (0.03, 0.94), (0.03, 0.03), (0.485, 0.485), (0.03, 0.485), (0.485, 0.03))]; fein = [((i + 0.33) / teil, (j + 0.33) / teil) for i in range(teil) for j in range(teil - i)]
            for nb, (u, v) in enumerate(bary + fein):
                idx = np.flatnonzero(~offen & (lang > 0.10)) if nb >= len(bary) else np.flatnonzero(~offen)
                if not len(idx): continue
                O = (E[idx, 0] * (1 - u - v) + E[idx, 1] * u + E[idx, 2] * v + N[idx] * 6e-4).astype(np.float32); frei = np.zeros(len(idx), bool); w = nb * 0.7; cw, sw = np.cos(w), np.sin(w)
                for d in st:
                    r_ = np.flatnonzero(~frei)
                    if not len(r_): break
                    i_ = idx[r_]; D = (X[i_] * (d[0] * cw - d[1] * sw) + Y[i_] * (d[0] * sw + d[1] * cw) + N[i_] * d[2]).astype(np.float32); frei[r_[sc.run(O[r_], D, query='DISTANCE') > e * 0.2]] = True
                offen[idx[frei]] = True
            weg += int((~offen).sum()); m.F = m.F[offen]; m.K = m.K[offen]
        return weg

    # -------------------------------------------------------------- Ausgabe
    def _prims(s, m, cache, o=(0, 0, 0)):
        out = []
        for k in np.unique(m.K):
            F = m.F[m.K == k]; i, inv = np.unique(F, return_inverse=True); d = STOFFE[MATS[k]]
            out.append(dict(pos=m.P[i] - o, nrm=m.N[i], uv=m.U[i] if d.get('tex') else None, col=m.C[i], col16=True, idx=inv.ravel(), mat=cache(MATS[k])))
        return out

    def knoten(s, g, cache, clip=False):
        kids, kan = [], []; zt = np.linspace(0, DUR, int(DUR * 8) + 1); n = PFX + s.name
        if s.fest.tris: kids.append(g.node(n + '_Fest' if clip else None, g.mesh(n + '_Fest' if clip else None, s._prims(s.fest, cache))))
        for i, p in enumerate(s.teile):
            mo = p['mo']; nm = p.get('name') or f'{n}_Teil{i}'; ex = {'bewegung': mo.kind, 'drehpunkt': [round(float(x), 4) for x in p['pivot']], 'mov': mo.mov()} if mo else None
            if not clip: kids.append(g.node(nm, g.mesh(None, s._prims(p['m'], cache)), extras=ex)); continue
            nd = g.node(nm, g.mesh(nm, s._prims(p['m'], cache, p['pivot'])), t=p['pivot'], extras=ex); kids.append(nd); p['_k'] = nd
            if mo:
                ss = [mo(t) for t in zt]
                if mo.kind not in ('dampf', 'funken', 'tropfen'): ss[-1] = ss[0]
                if mo.osc or mo.spin: kan.append((nd, 'rotation', zt, qfix([q['r'] for q in ss])))
                if any(np.abs(q['t']).max() > 1e-9 for q in ss): kan.append((nd, 'translation', zt, [p['pivot'] + q['t'] for q in ss]))
                if any(np.abs(q['s'] - 1).max() > 1e-9 for q in ss): kan.append((nd, 'scale', zt, [q['s'] for q in ss]))
        for i, w in enumerate(s.tuecher):
            m = w['m']; hoehe = max(0.05, w['oben'] - m.P[:, 1].min()); nm = f'{n}_Tuch{i}'
            ex = {'bewegung': 'tuch', 'drehpunkt': [round(float(m.P[:, 0].mean()), 4), round(float(w['oben']), 4), round(float(m.P[:, 2].mean()), 4)], 'mov': [0, *(float(x) for x in w['axis']), 0, round(w['cyc'] / DUR, 5), 0, 0, 1, 1, round(float(hoehe), 4), 0, w['weg']]}
            pr = s._prims(m, cache)
            if clip:
                for q in pr:
                    u = np.clip((w['oben'] - q['pos'][:, 1]) / hoehe, 0, 1); ph = -4.2 * u + 3.1 * q['pos'][:, 0]; A = (w['weg'] * u ** 1.3)[:, None] * w['axis']; q['targets'] = [(A * np.cos(ph)[:, None], None), (A * np.sin(ph)[:, None], None)]
            nd = g.node(nm, g.mesh(nm if clip else None, pr), extras=ex); kids.append(nd)
            if clip: a = TAU * w['cyc'] * zt / DUR; kan.append((nd, 'weights', zt, np.stack([np.cos(a), -np.sin(a)], 1)))
        ex = {}
        if s.licht: ex['licht'] = [[round(float(x), 4) for x in q] for q in s.licht]
        if s.ersetzt: ex['ersetzt'] = s.ersetzt
        r = g.node(n, None, children=kids, extras=ex or None, root=True)
        if clip:
            if kan: g.animation('Idle', kan)
            for nm, fn in s.clips: g.animation(nm, fn(s))
        return r

    def einzeln(s, pfad):
        g = GLB(); tx = {}; g.save_tex = None
        def tex(n): 
            if n not in tx: tx[n] = g.textur(uri=n + '.jpg', name=n)
            return tx[n]
        s.knoten(g, stoffe(g, lambda: tex('MO_Farbe'), lambda: tex('MO_Relief')), clip=True); return g.save(pfad)


def stoffe(g, farbe, relief=None):
    c = {}
    def f(k):
        if k not in c:
            d = STOFFE[k]; t = d.get('tex'); c[k] = g.material(d['name'], emissive=d.get('emissive', (0, 0, 0)), rough=d['rough'], base_tex=farbe() if t else None, normal_tex=relief() if t and relief else None)
        return c[k]
    return f

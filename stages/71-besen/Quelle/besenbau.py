"""Bauen: python3 besenbau.py [Name,Name|rang*] [--nur=pc,q]   BAU = Ordner für die Spielfassungen (vor dem Packen)
Je Besen eine Datei mit Skelett und drei Bewegungen (Idle = schwebt, Ladung = volle Fahrt, Wirken = Schub beim Aufsteigen). Zusätze an den Knochen (extras):
dreh = Dauerdrehung, lenk = Ausschlag bei Kurven- und Steigflug."""
import os, sys, json, time, zlib, glob, importlib, fnmatch, struct
import multiprocessing as mp
import numpy as np
HIER = os.path.dirname(os.path.abspath(__file__)); import stage; sys.path[:0] = [stage.Q15]; sys.path.insert(0, HIER)
import stabbau, bau
from stabbau import Stab, S, M, MATS, KLEID
from gltf import GLB
BAU = os.environ.get('BAU', os.path.join(HIER, '..', 'Bau')); REG = {}
RANG = ['gewoehnlich', 'selten', 'episch', 'legendaer', 'mythisch', 'goettlich']


def besen(rang, nr, name, farbe, note='', **x):
    def d(fn): REG[f'{rang}_{nr}'] = dict(fn=fn, de=name, farbe=farbe, note=note, **x); return fn
    return d


def knapp(t, V, tol):
    """Schlüsselbilder weglassen, die eine gerade Verbindung auf tol genau trifft."""
    n = len(t); halt = np.zeros(n, bool); halt[[0, -1]] = True; st = [(0, n - 1)]
    while st:
        a, b = st.pop()
        if b - a < 2: continue
        k = np.arange(a + 1, b); w = ((t[k] - t[a]) / (t[b] - t[a]))[:, None]; e = np.abs(V[k] - V[a] * (1 - w) - V[b] * w).max(1); i = int(e.argmax())
        if e[i] > tol: halt[k[i]] = True; st += [(a, int(k[i])), (int(k[i]), b)]
    return halt


_anim = GLB.animation
def animation(self, name, ch):
    out = []
    for c in ch:
        t, V = np.asarray(c[2], float), np.asarray(c[3], float); h = knapp(t, V, {'rotation': .0022, 'translation': .0022, 'scale': .004}[c[1]]); out.append((c[0], c[1], t[h], V[h]))
    return _anim(self, name, out)
GLB.animation = animation


class Besen(Stab):
    nur = ('Idle', 'Ladung', 'Wirken')
    def __init__(s, *a, **k): super().__init__(*a, **k); s.L = {}; s.biegung = None
    def kn(s, name, p, eltern='Stab', lenk=None, **b):
        """lenk = dict(k=(Achse, Grad bei voller Rechtskurve), s=(Achse, Grad bei vollem Steigflug), z=Trägheit 0..1)"""
        n = super().kn(name, p, eltern, **b)
        if lenk: s.L[name] = lenk
        return n
    def kette(s, vor, pfad, eltern='Stab', **b):
        n = []; fn = b.pop('fn', None)
        for i, p in enumerate(pfad): n.append(s.kn(f'{vor}{i}', p, n[-1] if n else eltern, **(fn(i) if fn else b)))
        return n
    def entlang(s, m, namen, weich=1.0):   # wie im Stabbau, aber die Lage der Knochen erst beim Schreiben lesen (die Biegung kommt später)
        def g(P):
            A = np.array([s.P[k] for k in namen]); A = np.vstack([A, A[-1] + (A[-1] - A[-2] if len(A) > 1 else [0, .1, 0])]); d = np.full(len(P), 1e9); t = np.zeros(len(P))
            for i in range(len(A) - 1): v = A[i + 1] - A[i]; u = np.clip((P - A[i]) @ v / max(1e-9, v @ v), 0, 1); e = np.linalg.norm(P - A[i] - u[:, None] * v, axis=1); b = e < d - 1e-9; d[b] = e[b]; t[b] = i + u[b]
            t = t - .5; i0 = np.clip(np.floor(t), 0, len(namen) - 1).astype(int); i1 = np.clip(i0 + 1, 0, len(namen) - 1); f = np.clip(t - i0, 0, 1); W = np.zeros((len(P), len(namen))); np.add.at(W, (np.arange(len(P)), i0), 1 - f); np.add.at(W, (np.arange(len(P)), i1), f); return W
        s.netze.append([m, (list(namen), g)]); return s
    def biege(s):
        """Der Stiel ist gerade gebaut und wird hier samt allem, was daran hängt, gebogen. biegung(y) -> (x, z)"""
        f = s.biegung
        if not f: return
        def lage(P, N=None):
            y = P[:, 1]; h = .01; x, z = f(y); x1, z1 = f(y + h); x0, z0 = f(y - h); T = np.stack([(x1 - x0) / (2 * h), np.ones_like(y), (z1 - z0) / (2 * h)], 1); T /= np.linalg.norm(T, axis=1, keepdims=True)
            X = np.stack([T[:, 1], -T[:, 0], 0 * y], 1); X /= np.linalg.norm(X, axis=1, keepdims=True); Z = np.cross(X, T); Q = np.stack([x, y, z], 1) + X * P[:, :1] + Z * P[:, 2:]
            return Q if N is None else (Q, X * N[:, :1] + T * N[:, 1:2] + Z * N[:, 2:])
        weg = {id(m): m for m, _ in s.netze}
        for i, q in enumerate(s.netze):
            m = q[0].kopie()
            if len(m.P): m.P, m.N = lage(m.P, m.N)
            q[0] = m
        for k in s.K[1:]: s.P[k] = lage(s.P[k][None])[0]
    def fertig(s, strahlen=24, ao=.36): s.biege(); KLEID.add(s.name) if isinstance(KLEID, set) else None; return super().fertig(strahlen, ao)   # KLEID: offene Enden (Zweige, Federkiele) bleiben offen, das spart ein Fünftel


def zusatz(pfad, L):
    """lenk an die Knochen schreiben"""
    b = open(pfad, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); rest = b[20 + n:]
    for q in J['nodes']:
        if q.get('name') in L: l = L[q['name']]; q.setdefault('extras', {})['lenk'] = [[round(float(x), 3) for x in (*np.asarray(l[k][0], float) / np.linalg.norm(l[k][0]), l[k][1])] if k in l else 0 for k in 'ks'] + [l.get('z', .5)]
    # Genauigkeit, die man sehen kann: Lagen auf 0,06 mm, Normalen auf 1 %, Farben auf 1,5 %; das spart beim Packen
    B = bytearray(rest); o0 = 8
    for m in J['meshes']:
        for p in m['primitives']:
            for k, a in p['attributes'].items():
                A = J['accessors'][a]; v = J['bufferViews'][A['bufferView']]; T = {5126: np.float32, 5123: np.uint16}.get(A['componentType'])
                if T is None or k not in ('POSITION', 'NORMAL', 'COLOR_0', 'TEXCOORD_0') or v.get('byteStride'): continue
                c = int(A['type'][-1]); x = np.frombuffer(B, T, A['count'] * c, o0 + v.get('byteOffset', 0) + A.get('byteOffset', 0)); f = {'POSITION': 4096, 'NORMAL': 100, 'TEXCOORD_0': 4096}.get(k); g = 2.0 ** (np.floor(np.log2(np.maximum(x, 1.))) - 5); x[:] = np.round(x * f) / f if f else np.minimum(65535, np.round(x / g) * g)
    rest = bytes(B)
    j = json.dumps(J, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); b = b'glTF' + struct.pack('<II', 2, 20 + len(j) + len(rest)) + struct.pack('<I', len(j)) + b'JSON' + j + rest; open(pfad, 'wb').write(b); return len(b)


def eins(job):
    n, art = job; t = time.time()
    try:
        e = REG[n]; S.art = art; S.q = {'voll': 1.0, 'pc': e.get('pc', .72), 'q': e.get('q', .40)}[art]; S.fq = e.get('fq', .3); S.spar = False; S.rng = np.random.default_rng(zlib.crc32(n.encode())); a = Besen(n, e['de'], e['farbe'], 'Besen', e['note']); e['fn'](a); a.fertig({'voll': 40, 'pc': 26}.get(art, 20)); pf = f"{BAU}/kit/{n}{'_mobil' if art == 'q' else ''}.glb"; a.schreiben(pf); kb = zusatz(pf, a.L) / 1024; lo, hi = a.box()
        return n, art, dict(tri=a.tris(), kb=round(kb), min=[round(float(x), 3) for x in lo], max=[round(float(x), 3) for x in hi], knochen=len(a.K)), time.time() - t
    except Exception as x: import traceback; z = traceback.extract_tb(x.__traceback__); return n, art, None, ' < '.join(f'{os.path.basename(q.filename)}:{q.lineno}' for q in z[::-1][:6]) + ' ' + repr(x)[:300]


def main():
    import besenbau
    for f in sorted(glob.glob(HIER + '/g_*.py')): importlib.import_module(os.path.basename(f)[:-3])
    REG.update(besenbau.REG); arg = [a for a in sys.argv[1:] if not a.startswith('--')]; namen = [n for n in REG if not arg or any(fnmatch.fnmatch(n, q) for q in arg[0].split(','))]; nur = next((a[6:].split(',') for a in sys.argv if a.startswith('--nur=')), ['pc', 'q']); t0 = time.time(); os.makedirs(f'{BAU}/kit', exist_ok=True); pf = f'{BAU}/bau.json'; tab = json.load(open(pf)) if os.path.exists(pf) else {}
    with mp.get_context('fork').Pool(int(os.environ.get('PROZ', 4))) as p:
        for n, art, a, dt in p.imap_unordered(eins, [(n, s) for n in namen for s in nur]):
            if a is None: print('FEHLER', n, art, dt); continue
            e = REG[n]; t = tab.setdefault(n, {}); t.update(de=e['de'], farbe=e['farbe'], note=e['note']); t[art] = a; print(n.ljust(14), art.ljust(3), str(a['tri']).rjust(7), str(a['kb']).rjust(6), 'KB', a['min'], a['max'], a['knochen'], 'Knochen', round(dt, 1), 's', flush=True)
    json.dump(tab, open(pf, 'w'), ensure_ascii=False); print('fertig', round(time.time() - t0, 1), 's')


if __name__ == '__main__': main()

"""Prunk-Skins bauen: python3 prunkbau.py [Name_Skin,…] [--schnell] [--nurform]
Ergebnis: $BAU/prunk/<Name>_<Skin>.glb und _mobil.glb (mit Bildern, gepackt); --voll zusätzlich Modelle/<Name>_<Skin>.glb in voller Feinheit."""
import sys, os, json, time, subprocess, gc
os.environ.setdefault('NUMBA_NUM_THREADS', '1')
HIER = os.path.dirname(os.path.abspath(__file__)); ST = os.path.abspath(os.path.join(HIER, '..')); sys.path[:0] = [HIER, os.path.join(ST, '..', '13-runenmagier', 'Quelle'), os.path.join(ST, '..', 'werkstatt')]
import stage, wesen as W, figur, prunkbew as PB, tracht as T_
import numpy as np
from PIL import Image
BAU = os.environ['BAU']; Z = f'{BAU}/prunk'; SCHNELL = '--schnell' in sys.argv; FORM = '--nurform' in sys.argv; VOLL = '--voll' in sys.argv; TRI = (80000, 21500); GES = (17000, 5200); PACK = f'{HIER}/prunk_pack.mjs'
import importlib, glob
for f in sorted(glob.glob(f'{HIER}/k_*.py')): importlib.import_module(os.path.basename(f)[:-3])
from rezept import REZ


def im(A): return Image.fromarray((np.clip(A, 0, 1) * 255 + .5).astype(np.uint8))
def ausduennen(t, q, tol):
    """Schlüsselbilder weglassen, die dazwischen ohnehin herauskommen (gleichmäßiges Raster je Clip)."""
    n = len(t)
    for s in (4, 3, 2):
        if (n - 1) % s or n < 3 * s: continue
        i = np.arange(0, n, s); r = np.stack([np.interp(t, t[i], q[i, k]) for k in range(q.shape[1])], 1)
        if q.shape[1] == 4: r /= np.maximum(np.linalg.norm(r, axis=1, keepdims=True), 1e-9)
        if np.abs(r - q).max() < tol: return t[i], q[i]
    return t, q


def export(w, pfad, P, N, UV, F, J, W_, bilder, tol=.006):
    from gltf import GLB, qfix; import ding
    g = ding.SchlankGLB('Runenwaechter Prunk'); tx = [g.textur(b, 'image/webp' if b[:4] == b'RIFF' else 'image/jpeg', name=n) if b else None for b, n in zip(bilder, ('Farbe', 'Relief', 'Glut'))]; m = g.material('Runes', rough=.72, base_tex=tx[0], normal_tex=tx[1])
    if tx[2] is not None: g.j['materials'][m]['emissiveTexture'] = {'index': tx[2]}; g.j['materials'][m]['emissiveFactor'] = [1.0, 1.0, 1.0]
    kn = [g.node(b, t=w.ruhe(b)) for b in w.K]; ix = {b: i for i, b in enumerate(w.K)}
    for b in w.K:
        if w.E[b]: g.add_child(kn[ix[w.E[b]]], kn[ix[b]])
    g.j['scenes'][0]['nodes'].append(kn[0]); ibm = []
    for b in w.K: X = np.eye(4); X[:3, 3] = -w.P[b]; ibm.append(X.T.reshape(-1))
    sk = g.skin(kn, ibm, skeleton=kn[0]); us, inv = np.unique(F, return_inverse=True); b4 = lambda a: g.acc(a, 5121, False, 34962); w8 = np.round(W_[us] * 255); w8[:, 0] += 255 - w8.sum(1)
    A = {'POSITION': g.acc(P[us].astype(np.float32), target=34962, minmax=True), 'NORMAL': g.acc(W.norm(N[us]).astype(np.float32), target=34962), 'TEXCOORD_0': g.acc(UV[us].astype(np.float32), target=34962), 'JOINTS_0': b4(J[us].astype(np.uint8)), 'WEIGHTS_0': GLB.acc(g, w8.astype(np.uint8), 5121, True, 34962)}
    i = g.acc(inv.ravel().astype(np.uint32), 5125 if len(us) > 65535 else 5123, target=34963); g.j['meshes'].append({'name': 'Figur', 'primitives': [{'attributes': A, 'indices': i, 'material': m}]}); g.node('Figur', 0, skin=sk, root=True)
    for nm, c in w.clips.items():
        t = c['t']; ch = []
        for b in w.K:
            q = c['rot'].get(b)
            if q is not None and np.abs(q - q[0]).max() > 1e-4: q = np.array(qfix(list(q))); t_, q_ = ausduennen(t, q, tol); ch.append((kn[ix[b]], 'rotation', t_, q_))
            elif q is not None and abs(q[0][3]) < .999999: ch.append((kn[ix[b]], 'rotation', t[[0, -1]], [q[0], q[0]]))
            for d, art in ((c['pos'], 'translation'), (c['scl'], 'scale')):
                v = d.get(b)
                if v is not None and np.abs(v - (w.ruhe(b) if art == 'translation' else 1)).max() > 1e-4: t_, v_ = ausduennen(t, v, tol * .7); ch.append((kn[ix[b]], art, t_, v_))
        g.animation(nm, ch)
    g.save(pfad); return round(os.path.getsize(pfad) / 1024)


def eins(n):
    t0 = time.time(); r = REZ[n]; w = r['bau'](TRI); w.netz(); w.abwickeln(); w.zeit['a'] = time.time() - t0; w.federn(); [w.am_boden(*a) for a in getattr(w, 'boden', [])]; w.zeit['federn'] = time.time() - t0 - w.zeit['a']
    w.fein = w.feiner(1 if SCHNELL else 2); P, N, UV, F, PG = w.fein; t1 = time.time(); w.aov = w.ao(P, N, F, PG, 24 if SCHNELL else 48) if not FORM else np.ones(len(P)); w.zeit['ao'] = time.time() - t1; nv = 1024 if SCHNELL else 2048; w.backen(nv); jp = lambda i, n_, q: W._bild(i.resize((n_, n_), Image.LANCZOS) if i.width != n_ else i, 'WEBP', q); fa, re = im(w.farbe), im(w.relief); gl = im(w.glut) if w.glut is not None else None; os.makedirs(Z, exist_ok=True); T = dict(knochen=len(w.K), clips={k: round(float(c['t'][-1]), 2) for k, c in w.clips.items()})
    G1 = np.zeros(len(w.V), int); G1[w.F.ravel()] = np.repeat(w.FG, 3); J, W_ = w.haut_gewichte(w.V, G1); Vw = w._warp(w.V) / w.gr; T['dreiecke'] = [len(w.F)]
    for k, (e, ziel, nt, ng) in enumerate((('', TRI[0], nv, nv // 2), ('_mobil', TRI[1], nv // 2, nv // 4))):
        f = W.geteilt(w, Vw, w.F, w.FG, ziel, GES[k], k == 1) if len(w.F) > 1.05 * ziel else w.F; T['dreiecke'].append(len(f)); d = f'{Z}/{n}{e}.glb'; export(w, d, w.V if k == 0 else W.einzug(w), w.N, w.UV, f, J, W_, [jp(fa, nt, 80 if k == 0 else 78), jp(re, nt // 2, 76) if k == 0 else None, jp(gl, ng, 78) if gl else None], .006 if k == 0 else .012); subprocess.run(['node', PACK, d], check=True, capture_output=True); T['kb' + e] = round(os.path.getsize(d) / 1024)
    c = w.clips['Idle']; J2 = None; T['kasten'] = [w.V.min(0).round(2).tolist(), w.V.max(0).round(2).tolist()]; return n, T, w.zeit, time.time() - t0


def sicher(n):
    try: return eins(n)
    except Exception as e: import traceback; return n, None, ' < '.join(f'{os.path.basename(q.filename)}:{q.lineno}' for q in traceback.extract_tb(e.__traceback__)[::-1][:6]) + ' ' + repr(e)[:300], 0


if __name__ == '__main__':
    import multiprocessing as mp; arg = [a for a in sys.argv[1:] if not a.startswith('--')]; namen = [n for a in (arg[0].split(',') if arg else ['']) for n in REZ if n.startswith(a)]; os.makedirs(Z, exist_ok=True); tab = f'{BAU}/prunk.json'
    with mp.get_context('fork').Pool(min(int(os.environ.get('PROZ', 2)), len(namen)), maxtasksperchild=1) as p:
        for n, t, z, s in p.imap_unordered(sicher, namen):
            if t is None: print('FEHLER', n, z, flush=True); continue
            A = json.load(open(tab)) if os.path.exists(tab) else {}; A[n] = t; json.dump(A, open(tab, 'w'), ensure_ascii=False, indent=1); print(n, f'{s:.0f}s', {k: t[k] for k in ('dreiecke', 'kb', 'kb_mobil', 'knochen', 'kasten')}, {k: round(v, 1) if isinstance(v, float) else v for k, v in z.items()}, flush=True)

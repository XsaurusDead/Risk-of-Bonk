"""Runenmagier bauen: python3 magierbau.py [Name,Name] [--schnell] [--nurform]
Ergebnis: Modelle/Kreaturen/<Name>.glb (volle Fassung; anderer Ordner mit VOLL=…), $BAU/figuren/<Name>.glb, <Name>_mobil.glb (ohne Farbbild) und je Skin <Name>_<Skin>.webp, <Name>_<Skin>_mobil.webp"""
import sys, os, json, time
os.environ.setdefault('NUMBA_NUM_THREADS', '2')
HIER = os.path.dirname(os.path.abspath(__file__)); ST = os.path.abspath(os.path.join(HIER, '..')); sys.path[:0] = [HIER, os.path.join(ST, '..', 'werkstatt')]
import stage, wteile, wesen as W, figur
import numpy as np
from PIL import Image
import k_magier
BAU = os.environ['BAU']; Z = f'{BAU}/figuren'; VOLL = os.environ.get('VOLL') or f'{ST}/Modelle/Kreaturen'; SCHNELL = '--schnell' in sys.argv; FORM = '--nurform' in sys.argv; GES = (17000, 5200)   # Dreiecke für das Gesicht (PC, Quest)


def im(A): return Image.fromarray((np.clip(A, 0, 1) * 255 + .5).astype(np.uint8))


def export(w, pfad, P, N, UV, Fs, J, W_, bilder, mime, namen):
    """Wie Wesen.export, aber je Schmuckstufe ein eigenes Netz am selben Skelett."""
    from gltf import GLB, qfix; import ding
    g = ding.SchlankGLB('Runenwaechter Magier'); tx = [g.textur(b, mime, name=n) if b else None for b, n in zip(bilder, ('Farbe', 'Relief', 'Glut'))]; m = g.material('Runes', rough=.82, base_tex=tx[0], normal_tex=tx[1])
    if tx[2] is not None: g.j['materials'][m]['emissiveTexture'] = {'index': tx[2]}; g.j['materials'][m]['emissiveFactor'] = [1.0, 1.0, 1.0]
    kn = [g.node(b, t=w.ruhe(b)) for b in w.K]; ix = {b: i for i, b in enumerate(w.K)}
    for b in w.K:
        if w.E[b]: g.add_child(kn[ix[w.E[b]]], kn[ix[b]])
    g.j['scenes'][0]['nodes'].append(kn[0]); ibm = []
    for b in w.K: X = np.eye(4); X[:3, 3] = -w.P[b]; ibm.append(X.T.reshape(-1))
    sk = g.skin(kn, ibm, skeleton=kn[0]); tri = {}
    for nm, F in zip(namen, Fs):
        us, inv = np.unique(F, return_inverse=True); b4 = lambda a: g.acc(a, 5121, False, 34962); w8 = np.round(W_[us] * 255); w8[:, 0] += 255 - w8.sum(1)
        A = {'POSITION': g.acc(P[us].astype(np.float32), target=34962, minmax=True), 'NORMAL': g.acc(W.norm(N[us]).astype(np.float32), target=34962), 'TEXCOORD_0': g.acc(UV[us].astype(np.float32), target=34962), 'JOINTS_0': b4(J[us].astype(np.uint8)), 'WEIGHTS_0': GLB.acc(g, w8.astype(np.uint8), 5121, True, 34962)}
        i = g.acc(inv.ravel().astype(np.uint32), 5125 if len(us) > 65535 else 5123, target=34963); g.j['meshes'].append({'name': nm, 'primitives': [{'attributes': A, 'indices': i, 'material': m}]}); g.node(nm, len(g.j['meshes']) - 1, skin=sk, root=True); tri[nm] = len(F)
    for nm, c in w.clips.items():
        t = c['t']; ch = []
        for b in w.K:
            q = c['rot'].get(b)
            if q is not None and np.abs(q - q[0]).max() > 1e-5: ch.append((kn[ix[b]], 'rotation', t, qfix(list(q))))
            elif q is not None and abs(q[0][3]) < .999999: ch.append((kn[ix[b]], 'rotation', t[[0, -1]], [q[0], q[0]]))
            for d, art in ((c['pos'], 'translation'), (c['scl'], 'scale')):
                v = d.get(b)
                if v is not None and np.abs(v - (w.ruhe(b) if art == 'translation' else 1)).max() > 1e-6 * w.gr: ch.append((kn[ix[b]], art, t, list(v)))
        g.animation(nm, ch)
    g.save(pfad); return dict(tri=tri, kb=round(os.path.getsize(pfad) / 1024))


def eins(n):
    t0 = time.time(); fn = wteile.REG[n]['fn']; skins = figur.SKINS.get(n, ['Grund']); pal = [figur.PAL.get(s) for s in skins]; w = fn(pal[0]) if pal[0] else fn(); w.netz(); w.abwickeln(); w.federn(); [w.am_boden(*a) for a in getattr(w, 'boden', [])]
    slot = np.array([p.get('slot', 1) for p in w.teile]); sl = lambda FG: np.where(FG >= 1000, slot[np.clip(FG - 1000, 0, len(slot) - 1)], 1); w.fein = w.feiner(1 if SCHNELL else w.unter); P, N, UV, F, PG = w.fein; w.aov = w.ao(P, N, F, PG) if not FORM else np.ones(len(P)); T = dict(tri={})
    nv = 1024 if SCHNELL else w.tex; w.backen(nv); jp = lambda i, n_, q, art='WEBP': W._bild(i.resize((n_, n_), Image.LANCZOS) if i.width != n_ else i, art, q); fa, re = im(w.farbe), im(w.relief); os.makedirs(Z, exist_ok=True); os.makedirs(VOLL, exist_ok=True)
    def mit(p):   # gleiche Form, andere Farben
        v = fn(p); v.haare_fertig(); v.gl = [g.fertig() for g in v.gruppen.values()]; v.V, v.F, v.FG, v.U, v.N, v.UV, v.fein, v.aov, v.zeit, v.vm, v.nsdf = w.V, w.F, w.FG, w.U, w.N, w.UV, w.fein, w.aov, {}, w.vm, w.nsdf; v.C = np.concatenate([np.ones((w.nsdf, 3))] + [q['m'].C for q in v.teile])[w.vm]; return v
    gl = im(w.glut) if w.glut is not None else None
    if pal[0] and not SCHNELL: v = mit(figur.WEISSGLUT); v.backen(nv // 2); gm = im(v.glut).convert('L').convert('RGB')
    else: gm = gl.resize((nv // 2, nv // 2)) if gl else None
    SF = sl(PG[F[:, 0]]); st = sorted(set(SF)); J, W_ = w.haut_gewichte(P, PG); jj = lambda i, q: W._bild(i, 'JPEG', q)
    T['voll'] = export(w, f'{VOLL}/{n}.glb', P, N, UV, [F[SF == 1]], J, W_, [jj(fa, 90), jj(re, 88), jj(gl.resize((nv // 2, nv // 2)), 88) if gl else None], 'image/jpeg', [n])
    G1 = np.zeros(len(w.V), int); G1[w.F.ravel()] = np.repeat(w.FG, 3); J1, W1 = w.haut_gewichte(w.V, G1); S1 = sl(G1); Vw = w._warp(w.V) / w.gr
    for i, q in enumerate(w.teile):
        if 'lupe' in q: c0, f = q['lupe']; m = G1 == 1000 + i; c = w._warp(np.asarray(c0)[None])[0] / w.gr; Vw[m] = c + (Vw[m] - c) * f
    for k, (ziel, datei, nt) in enumerate(((w.tri[0], n, nv), (w.tri[1], n + '_mobil', nv // 2))):
        Fs = []
        for s in st:
            m = S1[w.F[:, 0]] == s; f = w.F[m]; z = ziel if s == 1 else int(len(f) * (1 if k == 0 else .38)); Fs.append(W.geteilt(w, Vw, f, w.FG[m], z, GES[k], k == 1) if s == 1 else W.vereinfachen(Vw, w.N, w.UV, f, z) if len(f) > 1.05 * z else f)
        T[('pc', 'q')[k]] = export(w, f'{Z}/{datei}.glb', w.V if k == 0 else W.einzug(w), w.N, w.UV, Fs, J1, W1, [None, jp(re, nt, 80) if k == 0 else None, jp(gm, nt // 2, 84) if gm else None], 'image/webp', ['Figur' if s == 1 else f'Schmuck{s}' for s in st])
    for i, s in enumerate(skins):
        if SCHNELL and i: break
        f = fa if not i else None
        if f is None: v = mit(pal[i]); v.backen(nv); f = im(v.farbe)
        for z, q, e in ((nv, 86, ''), (nv // 2, 84, '_mobil')): b = jp(f, z, q); open(f'{Z}/{n}_{s}{e}.webp', 'wb').write(b); T.setdefault('bilder', {})[s + e] = len(b) // 1024
    T['kasten'] = [P.min(0).round(3).tolist(), P.max(0).round(3).tolist()]; T['clips'] = {k: round(float(c['t'][-1]), 2) for k, c in w.clips.items()}; T['de'] = wteile.REG[n]['de']; return n, T, w.zeit, time.time() - t0


def sicher(n):
    try: return eins(n)
    except Exception as e: import traceback; return n, None, ' < '.join(f'{os.path.basename(q.filename)}:{q.lineno}' for q in traceback.extract_tb(e.__traceback__)[::-1][:6]) + ' ' + repr(e)[:300], 0


if __name__ == '__main__':
    import multiprocessing as mp; arg = [a for a in sys.argv[1:] if not a.startswith('--')]; namen = arg[0].split(',') if arg else list(wteile.REG); tab = f'{BAU}/figuren.json'; T = json.load(open(tab)) if os.path.exists(tab) else {}
    with mp.get_context('fork').Pool(min(int(os.environ.get('PROZ', 2)), len(namen)), maxtasksperchild=1) as p:
        for n, t, z, s in p.imap_unordered(sicher, namen):
            if t is None: print('FEHLER', n, z, flush=True); continue
            T[n] = t; print(n, f'{s:.0f}s', {k: t[k] for k in ('voll', 'pc', 'q')}, t['bilder'], t['kasten'], {k: round(v, 1) if isinstance(v, (int, float)) else v for k, v in z.items()}, flush=True); json.dump(T, open(tab, 'w'), ensure_ascii=False, indent=1)

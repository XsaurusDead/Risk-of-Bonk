"""Alle Miniaturen rechnen und je Ebene ein Kit schreiben: karte_<ebene>.glb (PC) und karte_<ebene>_mobil.glb (Quest).
Ein Netz je Kit; extras.stuecke = {Name: [erste Ecke, Ecken, erster Index, Indizes, Maßstab, Laub]}. Lage als 16 Bit je Baustein, Farbe a = Leuchten."""
import sys, os, json, pickle, hashlib, re; from multiprocessing import Pool
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), '/home/user/Risk-of-Bonk/stages/0-zauberbilder/Quelle']
import numpy as np, miniatur as mi, sockel
SC = '/tmp/claude-0/s/770833075347/scratchpad'; D = SC + '/mini'; ZW = D + '/zw'; os.makedirs(ZW, exist_ok=True)
STAND = hashlib.md5(open(mi.__file__, 'rb').read()).hexdigest()[:8]
NIE5 = re.compile(r'Falllippe|Kettenzug|Zapfen|Hallenwand|Decke|Ringstueck'); NIE4 = re.compile(r'Sternenhimmel|Sonnenkristall|Hallensaeule|Glutader|Sandfall')


def liste(e):
    aus = []
    for z in json.load(open(f'{D}/ebene{e}.json')):
        g = max(z['gr']) * z['smax']; n = z['n']
        if mi.AUS.search(n) or g < (1.0 if e == 3 else 1.8) or (e == 5 and NIE5.search(n)) or (e == 4 and NIE4.search(n)): continue
        if e in (1, 4) and 0 not in z['w'] or e == 2 and set(z['w']) == {90}: continue
        aus.append((n, z))
    return aus
def eins(a):
    n, z = a; pf = f'{ZW}/{n}_{STAND}.pk'
    if not os.path.exists(pf): r = mi.einer(n, D, z); pickle.dump(r, open(pf + '.neu', 'wb')); os.replace(pf + '.neu', pf)
    return n, pickle.load(open(pf, 'rb'))
def schreibe(pfad, teile, st, e):
    from kern import Glb
    P, N, C, I, T = [], [], [], [], {}; v = i = 0
    for n, r in teile:
        q = r[st]; C0 = q['C']
        if e == 5:   # leuchtende Risse kommen aus eigenen Shadern des Spiels, hier wären sie weiß
            w = (q['G'] > .35) & (q['C'].min(1) > .45); C0 = q['C'].copy(); C0[w] = (1.0, .30, .035)
        s = float(np.abs(q['P']).max()); p = np.zeros((len(q['P']), 4), np.int16); p[:, :3] = np.round(q['P'] / s * 32767); k = np.zeros((len(p), 4), np.int8); k[:, :3] = np.round(q['N'] / np.maximum(np.linalg.norm(q['N'], axis=1, keepdims=True), 1e-9) * 127); c = np.round(np.concatenate([np.sqrt(np.clip(C0, 0, 1)), q['G'][:, None]], 1) * 255).astype(np.uint8)
        T[n] = [v, len(p), i, q['F'].size, round(s, 5), int(bool(mi.LAUB.search(n)))]; P.append(p); N.append(k); C.append(c); I.append(q['F'].ravel()); v += len(p); i += q['F'].size
    assert max(len(p) for p in P) < 65536; g = Glb(); g.j['asset']['generator'] = 'Weltenkarte'; g.j['extensionsUsed'] = g.j['extensionsRequired'] = ['KHR_mesh_quantization']; g.j['materials'] = [dict(name='Miniatur', pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=1))]
    P, N, C, I = np.concatenate(P), np.concatenate(N), np.concatenate(C), np.concatenate(I).astype(np.uint16); a = dict(POSITION=g.acc(P, 'VEC3', 34962, True, True, 3), NORMAL=g.acc(N, 'VEC3', 34962, True, False, 3), _MKF=g.acc(C, 'VEC4', 34962, True))
    g.j['meshes'] = [dict(name=f'MK_{e}', primitives=[dict(attributes=a, indices=g.acc(I, 'SCALAR', 34963), material=0)])]; g.j['nodes'] = [dict(name=f'MK_{e}', mesh=0, extras=dict(stuecke=T))]; g.j['scenes'][0]['nodes'] = [0]; g.schreib(pfad); return len(I) // 3, os.path.getsize(pfad)
if __name__ == '__main__':
    ziel = sys.argv[1]
    for e in map(int, sys.argv[2] if len(sys.argv) > 2 else '12345'):
        J = sorted(liste(e), key=lambda a: -max(a[1]['gr']))
        with Pool(3) as p: R = sorted(p.imap_unordered(eins, J, chunksize=1), key=lambda r: r[0])
        R = R + sockel.extra(e)
        for st, ex in (('pc', ''), ('q', '_mobil')): print(e, st, len(R), 'Stück', *schreibe(f'{ziel}/karte_{e}{ex}.glb', R, st, e), flush=True)

"""Alle Modelle einer Stage bauen.
  python3 bauen.py <Stage-Ordner> [Name,Name] [--kit] [--stufen]   BAU = Ordner für Zwischenergebnisse (Kits vor dem Packen, Stufenproben)
voll = Einzeldateien in Modelle/, pc und q = Fassungen für die Kits, dazu je Pflanze <Name>_mittel und <Name>_fern."""
import sys, os, json, zlib, time, importlib, glob
import multiprocessing as mp
import numpy as np
HIER = os.path.dirname(os.path.abspath(__file__)); ST = os.path.abspath(sys.argv[1]); sys.path[:0] = [HIER, os.path.join(ST, 'Quelle')]
import stage, bau, asset, teile, ding
from bau import S
for f in sorted(glob.glob(os.path.join(ST, 'Quelle', 'm_*.py'))): importlib.import_module(os.path.basename(f)[:-3])
BAU = os.environ.get('BAU', os.path.join(ST, 'Bau')); PFX = stage.PFX


def eins(job):
    try: return bauen(job)
    except Exception as e: import traceback; z = traceback.extract_tb(e.__traceback__); return job[0], job[1], None, ' < '.join(f'{os.path.basename(q.filename)}:{q.lineno}' for q in z[::-1][:4]) + ' ' + repr(e)[:160]


def bauen(job):
    name, art = job; e = teile.REG[name]; k = dict(e['k']); st = k.pop('stufen', 0); fein = k.pop('fein', None); t = time.time(); S.art = art; S.q = ding.STUFEN[art][0]
    if fein and art == 'q': S.q = fein   # dünne Teile auf der Quest nicht zu grob
    S.misch = float(e['k'].get('misch', os.environ.get('MISCH', 0))) if art == 'q' else 0.0; k.pop('misch', None); S.q += (ding.STUFEN['pc'][0] - S.q) * S.misch   # feinere Quest-Fassung
    S.spar = False; S.rng = np.random.default_rng(zlib.crc32(name.encode())); a = ding.Ding(name, e['de'], e['gruppe'], e['ersetzt'], e['note'], **k); e['fn'](a); a.heilen(); a.backen({'voll': 40, 'pc': 28}.get(art, 20)); a.weg = a.ausmisten(22) if art != 'voll' and not st else 0
    return name, art, a, time.time() - t


def stufen(name): return ['voll', 'pc', 'q'] + {0: [], 1: ['pcm', 'pcf', 'qm', 'qf'], 2: ['pcf', 'qf']}[teile.REG[name]['k'].get('stufen', 0)]


def bilder(px, qual, relief=True):
    if os.environ.get('OHNEBILD'): px = 4   # Zusatzkit: die Stoffe kommen beim Laden vom Hauptkit der Ebene (hd.js, zusatzHD)
    from PIL import Image; import io; out = {}
    for n in [PFX + '_Farbe'] + ([PFX + '_Relief'] if relief else []): b = io.BytesIO(); Image.open(f'{ST}/Texturen/{n}.png').convert('RGB').resize((px, px), Image.LANCZOS).save(b, 'WEBP', quality=qual, method=6); out[n] = b.getvalue()
    return out


def kit(A, art, pfad, px, qual, relief):
    from gltf import GLB; g = GLB(f'{stage.TITEL} / Runenwaechter'); B = bilder(px, qual, relief); T = {}
    def tex(n):
        if n not in T: T[n] = g.textur(B[n], 'image/webp', name=n)
        return T[n]
    c = ding.stoffe(g, lambda: tex(PFX + '_Farbe'), (lambda: tex(PFX + '_Relief')) if relief else None); n_ = 0
    for (n, q), a in A.items():
        if teile.REG[n]['kit'] == 'einzeln' or not q.startswith(art) or q == 'pc' and art == 'q': continue
        z = {art: '', art + 'm': '_mittel', art + 'f': '_fern'}.get(q)
        if z is not None: a.knoten(g, c, name=n + z); n_ += 1
    g.save(pfad); return n_, os.path.getsize(pfad)


if __name__ == '__main__':
    arg = [a for a in sys.argv[2:] if not a.startswith('--')]; namen = [n for n in teile.REG if any(n == x or x.endswith('*') and n.startswith(x[:-1]) for x in arg[0].split(','))] if arg else list(teile.REG); t0 = time.time(); os.makedirs(f'{ST}/Modelle', exist_ok=True); os.makedirs(f'{BAU}/kit', exist_ok=True); os.makedirs(f'{BAU}/stufen', exist_ok=True)
    for n in ('Farbe', 'Relief'):
        for z in (f'{ST}/Modelle', f'{BAU}/stufen'):
            q = open(f'{ST}/Texturen/{PFX}_{n}.jpg', 'rb').read(); p = f'{z}/{PFX}_{n}.jpg'
            if not os.path.exists(p) or open(p, 'rb').read() != q: open(p, 'wb').write(q)
    nur = [a[6:].split(',') for a in sys.argv if a.startswith('--nur=')]; jobs = [(n, s) for n in namen for s in stufen(n) if not nur or s in nur[0]]; out = {}; dauer = {}
    with mp.get_context('fork').Pool(int(os.environ.get('PROZ', 4))) as p:
        for n, s, a, dt in p.imap_unordered(eins, sorted(jobs, key=lambda j: j[1] != 'voll')):
            if a is None: print('FEHLER', n, s, dt); jobs.remove((n, s)); continue
            out[(n, s)] = a; dauer[n] = dauer.get(n, 0) + dt
    A = {j: out[j] for j in jobs}; tab = {}
    for (n, s), a in A.items():
        einz = teile.REG[n]['kit'] != 'kit'; pv = f'{ST}/Modelle/{PFX}_{n}.glb' if einz else f'{BAU}/stufen/{PFX}_{n}.glb'
        if s == 'voll': a.einzeln(pv)
        elif '--stufen' in sys.argv: a.einzeln(f'{BAU}/stufen/{PFX}_{n}_{s}.glb')
        d = tab.setdefault(n, dict(tri={})); d['tri'][s] = int(a.tris())
        if s == 'voll': lo, hi = a.ganz().box(); d.update(min=[round(float(x), 3) for x in lo], max=[round(float(x), 3) for x in hi], arten=a.arten(), clips=['Idle'] * a.bewegt + [c[0] for c in a.clips], kb=round(os.path.getsize(pv) / 1024))
    for n, d in tab.items(): print(n.ljust(26), ' '.join(f'{s}:{t}' for s, t in d['tri'].items()), d.get('min'), d.get('max'), d.get('kb'), 'KB', round(dauer[n], 1), 's')
    pf = f'{BAU}/bau.json'; alt = json.load(open(pf)) if os.path.exists(pf) and arg else {}; alt.update(tab); json.dump(alt, open(pf, 'w'))
    if '--kit' in sys.argv:
        for art, d, px, ql, rl in (('pc', f'{stage.NAME}.glb', 2048, 86, True), ('q', f'{stage.NAME}_mobil.glb', 1024, 84, False)): print(d, *kit(A, art, f'{BAU}/kit/{d}', px, ql, rl))
    print('fertig', round(time.time() - t0, 1), 's')

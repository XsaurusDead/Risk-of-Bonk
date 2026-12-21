"""Baut Azgoroth neu: python3 Quelle/build.py (Python 3.10+, numpy, Pillow, scikit-image, fast-simplification).
  v2/assets/creatures/Azgoroth.glb        volle Auflösung
  v2/assets/creatures/AzgorothQuest.glb   leichtere Fassung (gleiche Knochen und Clips)
  v2/assets/creatures/AzgorothPhoenix.glb und AzgorothPhoenixQuest.glb   zweite Form
  v2/assets/spells/<id>/<id>.glb + .json  22 Effekte im RuneFX-Format
  manifest.json                           Maße, Dreiecke, Clips"""
import os, sys, json, time, multiprocessing as mp
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import numpy as np
import drache, phoenix, anim, effekte, export
from skelett import BONES, N_LAVA


def tier(job):
    name, form, q = job; t = drache.join(list((drache if form == 'L' else phoenix).build(q).values())); d = os.path.join(ROOT, 'v2', 'assets', 'creatures'); os.makedirs(d, exist_ok=True)
    size, tris = export.write(os.path.join(d, name + '.glb'), t, anim.sample(30 if q == 1 else 20, form), name=name.replace('Quest', ''))
    return dict(name=name, datei=f'v2/assets/creatures/{name}.glb', dreiecke=tris, ecken=len(t.V), knochen=N_LAVA if form == 'L' else len(BONES), kb=round(size / 1024), min=np.round(t.V.min(0), 2).tolist(), max=np.round(t.V.max(0), 2).tolist(), hoehe=round(float(t.V[:, 1].max()), 2), clips={c[0]: c[1] for c in anim.CLIPS if form in c[4]})


def zauber(i):
    f = effekte.ALL[i](); d = os.path.join(ROOT, 'v2', 'assets', 'spells', f.id); os.makedirs(d, exist_ok=True); size, info = f.write(os.path.join(d, f.id + '.glb'), os.path.join(d, f.id + '.json'))
    return dict(id=f.id, name=f.name, art=f.kind, beschreibung=f.desc, datei=f'v2/assets/spells/{f.id}/{f.id}.glb', kb=round(size / 1024), clips=info)


if __name__ == '__main__':
    t0 = time.time(); drache.raw()
    with mp.get_context('fork').Pool(4) as p:
        a = p.map_async(tier, [('Azgoroth', 'L', 1.0), ('AzgorothPhoenix', 'P', 1.0), ('AzgorothQuest', 'L', 0.55), ('AzgorothPhoenixQuest', 'P', 0.4)], chunksize=1); b = p.map_async(zauber, range(len(effekte.ALL)), chunksize=1); K, Z = a.get(), b.get()
    json.dump({'paket': 'Azgoroth', 'fuer': 'Runenwächter 2, Ebene 5 (Der Höllenschlund), Schlüssel azgor', 'kreaturen': K, 'angriffe': Z}, open(os.path.join(ROOT, 'manifest.json'), 'w'), indent=1, ensure_ascii=False)
    for k in K: print(k['name'], k['dreiecke'], 'Dreiecke', k['kb'], 'KB')
    print(len(Z), 'Effekte', sum(z['kb'] for z in Z), 'KB', f'{time.time() - t0:.1f} s')

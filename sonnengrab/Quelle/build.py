"""Baut das komplette Sonnengrab-Paket neu: python Quelle/build.py (Python 3.10+, numpy, Pillow).
Ausgabe relativ zum Paketordner:
  Modelle/SG_*.glb                         100 Einzelmodelle, bewegte mit Clip 'Idle'
  v2/assets/sonnengrab.glb                    Sammel-Kit für loadKit (Präfix SG_, Grundpose, extras.mov)
  v2/assets/creatures/*.glb                10 Kreaturen (Gegner, Schwarm, Mini-Boss, Boss, Tier)
  v2/assets/spells/<id>/<id>.glb + .json   20 Angriffseffekte im RuneFX-Format
  manifest.json                            Namen, Maße, Dreiecke, Clips
"""
import os, sys, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import numpy as np
from reg import REG
import m_tempel, m_grab, m_hoehle, m_oase, m_schatz, m_wueste4  # noqa: F401  (registrieren die Modelle)
import m_gegner, m_angriffe
from asset import MATS, DUR
from gltf import GLB


def mk(*p):
    d = os.path.join(ROOT, *p); os.makedirs(d, exist_ok=True); return d


def main():
    t0 = time.time()
    man = {'paket': 'Sonnengrab', 'fuer': 'Runenwächter 2, Ebene 4 (Die versunkene Wüste)', 'einheiten': 'Meter, Y oben, Vorderseite +Z',
           'modelle': [], 'kreaturen': [], 'angriffe': []}
    # ---------------------------------------------------------------- Umgebung
    out = mk('Modelle'); kit = GLB('Sonnengrab / Runenwaechter'); cache = {}
    assets = [fn() for fn in REG]
    names = [a.name for a in assets]; assert len(names) == len(set(names)), 'doppelte Namen'
    for a in assets:
        size = a.write(os.path.join(out, a.name + '.glb'))
        a.kit_nodes(kit, cache)
        allm = a.all_mesh(); mn, mx = allm.bounds()
        moves = sorted({p['mo'].kind for p in a.parts if p['mo']} | {w['kind'] for w in a.waves})
        man['modelle'].append({'name': a.name, 'titel': a.de, 'gruppe': a.group, 'beschreibung': a.note, 'datei': f'Modelle/{a.name}.glb',
                               'dreiecke': a.tris(), 'kb': round(size / 1024, 1), 'min': [round(float(x), 3) for x in mn], 'max': [round(float(x), 3) for x in mx],
                               'clip': 'Idle' if a.animated else None, 'dauer': DUR if a.animated else None, 'bewegung': moves})
    kit_size = kit.save(os.path.join(mk('v2', 'assets'), 'sonnengrab.glb'))
    man['kit'] = {'datei': 'v2/assets/sonnengrab.glb', 'objekte': len(assets), 'kb': round(kit_size / 1024, 1),
                  'materialien': [MATS[k]['name'] for k in MATS if k in cache], 'dreiecke': sum(a.tris() for a in assets)}
    print(f'Umgebung: {len(assets)} Modelle, Kit {kit_size/1024:.0f} KB')
    # ---------------------------------------------------------------- Kreaturen
    cd = mk('v2', 'assets', 'creatures')
    for fn in m_gegner.CREATURES:
        R = fn(); size, ncol, tris = R.write(os.path.join(cd, R.name + '.glb'))
        mn, mx = R.mesh.bounds()
        man['kreaturen'].append({'datei': f'v2/assets/creatures/{R.name}.glb', 'name': R.name, 'dreiecke': tris, 'knochen': len(R.bones), 'kb': round(size / 1024, 1),
                                 'hoehe': round(float(mx[1]), 2), 'min': [round(float(x), 2) for x in mn], 'max': [round(float(x), 2) for x in mx],
                                 'clips': {c['name']: round(c['dur'], 2) for c in R.clips}})
    print(f'Kreaturen: {len(m_gegner.CREATURES)}')
    # ---------------------------------------------------------------- Angriffe
    for fn in m_angriffe.ALL:
        f = fn(); d = mk('v2', 'assets', 'spells', f.id)
        size, info = f.write(os.path.join(d, f.id + '.glb'), os.path.join(d, f.id + '.json'))
        man['angriffe'].append({'id': f.id, 'name': f.name, 'nutzer': f.user, 'art': f.kind, 'beschreibung': f.desc, 'datei': f'v2/assets/spells/{f.id}/{f.id}.glb',
                                'kb': round(size / 1024, 1), 'clips': info})
    print(f'Angriffe: {len(m_angriffe.ALL)}')
    json.dump(man, open(os.path.join(ROOT, 'manifest.json'), 'w'), indent=1, ensure_ascii=False)
    print(f'fertig in {time.time() - t0:.1f} s')


if __name__ == '__main__':
    main()

"""Nach dem Bau: Verzeichnis für doku.py und Spieldateien.  python3 fertig.py   (BAU und RW wie in ANLEITUNG.md)
Legt $BAU/bau.json und $BAU/kreaturen.json an und kopiert $BAU/figuren nach v2/assets/magier der Spielkopie."""
import os, json, shutil, glob
HIER = os.path.dirname(os.path.abspath(__file__)); ST = os.path.dirname(HIER); BAU = os.environ['BAU']; T = json.load(open(f'{BAU}/figuren.json')); K = {}
os.makedirs(f'{ST}/Modelle/Kreaturen', exist_ok=True)
for n, t in T.items():
    if os.path.exists(f'{ST}/Modelle/{n}.glb'): os.replace(f'{ST}/Modelle/{n}.glb', f'{ST}/Modelle/Kreaturen/{n}.glb')
    s = lambda k: dict(tri=t[k]['tri'].get('Figur') or t[k]['tri'][n], kb=t[k]['kb']); K[n] = dict(de=t['de'], art='Händler' if n == 'Haendler' else 'Magier', fassungen=dict(voll=s('voll'), pc=s('pc'), q=s('q')), kasten=t['kasten'], clips=list(t['clips']))
json.dump({}, open(f'{BAU}/bau.json', 'w')); json.dump(K, open(f'{BAU}/kreaturen.json', 'w'), ensure_ascii=False, indent=1)
z = f"{os.environ['RW']}/v2/assets/magier"; shutil.rmtree(z, ignore_errors=True); os.makedirs(z); [shutil.copy(f, z) for f in glob.glob(f'{BAU}/figuren/*')]
if not os.path.exists(f'{BAU}/kreaturen'): os.symlink(f'{ST}/Modelle/Kreaturen', f'{BAU}/kreaturen')
print(len(K), 'Figuren,', len(glob.glob(f'{z}/*')), 'Dateien im Spiel,', sum(os.path.getsize(f) for f in glob.glob(f'{z}/*')) >> 20, 'MB')

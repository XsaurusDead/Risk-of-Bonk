"""Online-Fassung einer Galerie packen: python3 online.py <Stage-Ordner> <Zielordner>   (MESHOPT gesetzt, RW = Spielkopie mit glb_pack.mjs)
Modelle verkleinern, in Pakete zu höchstens 5 MB bündeln, Seite, Bilder und Texturen dazulegen; danach mit publish_files veröffentlichen."""
import sys, os, json, glob, shutil, subprocess
from concurrent.futures import ThreadPoolExecutor
M, Z = map(os.path.abspath, sys.argv[1:3]); RW = os.environ['RW']; T = Z + '_glb'
for d in (Z, T): shutil.rmtree(d, ignore_errors=True)
os.makedirs(f'{Z}/Modelle'); os.makedirs(f'{T}/Kreaturen'); D = json.load(open(f'{M}/Quelle/doku.json')); J = json.load(open(f'{M}/manifest.json')); L = [m['datei'] for m in J['modelle']]
for d in L: shutil.copy(f'{M}/{d}', f"{T}/{d.split('/', 1)[1]}")
P = [f"{T}/{d.split('/', 1)[1]}" for d in L]
with ThreadPoolExecutor(4) as e: list(e.map(lambda i: subprocess.run(['node', f'{RW}/tools/assets/glb_pack.mjs', *P[i:i + 20]], check=True, capture_output=True), range(0, len(P), 20)))
n = 0; buf = b''; offen = []
def ab():
    global n, buf, offen
    if not offen: return
    f = f'Modelle/paket{n:02d}.bin'; open(f'{Z}/{f}', 'wb').write(buf)
    for m, a, l in offen: m['pack'] = [f, a, l, len(buf)]
    n += 1; buf = b''; offen = []
for m, p in zip(J['modelle'], P):
    d = open(p, 'rb').read(); m['kb'] = round(len(d) / 1024)
    if buf and len(buf) + len(d) > 5e6: ab()
    offen.append((m, len(buf), len(d))); buf += d + b'\0' * (-len(d) % 4)
ab(); json.dump(J, open(f'{Z}/manifest.json', 'w'), ensure_ascii=False)
for f in glob.glob(f'{M}/Modelle/*.jpg'): shutil.copy(f, f'{Z}/Modelle/')
shutil.copytree(f'{M}/Bilder', f'{Z}/Bilder'); shutil.copy(f"{M}/{D['datei']}.html", f'{Z}/index.html'); shutil.rmtree(T)
W = [os.path.relpath(f, Z) for f in sorted(glob.glob(f'{Z}/**/*', recursive=True)) if os.path.isfile(f)]; print(n, 'Pakete', len(W), 'Dateien', sum(os.path.getsize(f'{Z}/{f}') for f in W) >> 20, 'MB'); print(json.dumps([{'as': f, 'path': f'{Z}/{f}'} for f in W]))

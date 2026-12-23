"""Bilderblatt fürs Spiel: je Kanal eine Flamme (Rot Fackel, Grün Lagerfeuer, Blau Feuerwand), 8 x 8 Bilder als Schleife.
  python3 blatt.py <Ordner mit fackel.npy lager.npy vorhang.npy> <Zielordner>   ->  flammen.jpg (PC), flammen_mobil.jpg (Quest)"""
import sys, os, numpy as np
from PIL import Image
Q, Z = sys.argv[1:3]; os.makedirs(Z, exist_ok=True)
def blatt(b, h):
    B = np.zeros((h * 8, b * 8, 3), np.uint8)
    for k, art in enumerate(('fackel', 'lager', 'vorhang')):
        A = np.load(f'{Q}/{art}.npy').astype(np.float32); A = np.sqrt(np.clip(A / np.percentile(A.max((1, 2)), 60), 0, 1))   # Wurzel: feine Abstufung im Dunkeln
        for i in range(64):
            f = np.asarray(Image.fromarray(A[i].T[::-1]).resize((b, h), Image.LANCZOS)); f = np.clip(f, 0, 1)
            if k < 2: x = np.abs(np.linspace(-1, 1, b)); f = f * np.clip((1 - x) / .06, 0, 1)[None]
            f = f * np.clip(np.arange(h) / (h * .05), 0, 1)[:, None]   # Ränder schwarz, damit Nachbarbilder nicht hineinleuchten
            y, x = divmod(i, 8); B[y * h:y * h + h, x * b:x * b + b, k] = (f * 255 + .5).astype(np.uint8)
    return Image.fromarray(B)
for name, b, h, q in (('flammen', 128, 192, 90), ('flammen_mobil', 64, 96, 88)):
    p = f'{Z}/{name}.jpg'; blatt(b, h).save(p, quality=q, subsampling=0, optimize=True); print(p, os.path.getsize(p) // 1024, 'KB')

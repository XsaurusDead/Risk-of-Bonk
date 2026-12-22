"""Eigenlicht der Kreaturen: ein schwacher Anteil der Farbe kommt in das Leuchtbild. Im roten Licht der Stimmung „Glutsand“ schluckt Lapis sonst alles Licht
und Kheret steht als schwarzer Schattenriss in der Halle. Dunkle Farben bekommen mehr, helle fast nichts. Nebenbei blitzt beim Treffer der ganze Körper auf.
  python3 eigenlicht.py <Quellordner> <Zielordner>     (Spieldateien <Name>.glb und <Name>Quest.glb)"""
import sys, os, glob, json, struct, io
import numpy as np
from PIL import Image
DUNKEL, HELL = 0.17, 0.035   # Anteil der Farbe (linear) bei dunklen und hellen Stellen


def lin(s): return s ** 2.2


def schein(p, z):
    b = open(p, 'rb').read(); k = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + k]); o = 28 + k; V = j['bufferViews']; D = [b[o + v.get('byteOffset', 0):][:v['byteLength']] for v in V]
    m = j['materials'][0]
    if 'emissiveTexture' not in m: open(z, 'wb').write(b); return len(b) // 1024, len(b) // 1024   # ohne Leuchtbild (Fennek, ohnehin hell) unverändert
    quelle = lambda t: j['images'][next(iter(j['textures'][t['index']].get('extensions', {}).values()), j['textures'][t['index']]).get('source', j['textures'][t['index']].get('source'))]
    fa, gl = quelle(m['pbrMetallicRoughness']['baseColorTexture']), quelle(m['emissiveTexture']); G = Image.open(io.BytesIO(D[gl['bufferView']])).convert('RGB'); n = max(G.size[0], 512); G = G.resize((n, n), Image.LANCZOS)
    F = lin(np.asarray(Image.open(io.BytesIO(D[fa['bufferView']])).convert('RGB').resize((n, n), Image.LANCZOS)) / 255.0); g = lin(np.asarray(G) / 255.0); h = (F @ [.2126, .7152, .0722])[..., None]
    e = g + F * (HELL + (DUNKEL - HELL) * np.clip(1 - h / 0.35, 0, 1) ** 1.5); f = io.BytesIO(); Image.fromarray((np.clip(e, 0, 1) ** (1 / 2.2) * 255 + 0.5).astype(np.uint8)).save(f, 'WEBP', quality=82, method=6)
    D[gl['bufferView']] = f.getvalue(); aus = b''
    for v, d in zip(V, D): aus += b'\0' * (-len(aus) % 4); v['byteOffset'] = len(aus); v['byteLength'] = len(d); aus += d
    aus += b'\0' * (-len(aus) % 4); j['buffers'][0]['byteLength'] = len(aus); s = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode(); s += b' ' * (-len(s) % 4)
    open(z, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(s) + len(aus)) + struct.pack('<I', len(s)) + b'JSON' + s + struct.pack('<I', len(aus)) + b'BIN\0' + aus); return len(b) // 1024, os.path.getsize(z) // 1024


if __name__ == '__main__':
    os.makedirs(sys.argv[2], exist_ok=True)
    for p in sorted(glob.glob(sys.argv[1] + '/*.glb')): print(os.path.basename(p), '%d → %d KB' % schein(p, os.path.join(sys.argv[2], os.path.basename(p))))

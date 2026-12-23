"""geistfarbe.py – färbt die Geisterwesen in den Einzeldateien und Kachelstufen (im Spiel kommt die Farbe aus der Farbwelt des Zaubers).
  BAU=… python3 geistfarbe.py   (nach dem Bauen, vor dem Katalog)"""
import json, os, struct
M = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); BAU = os.environ['BAU']
F = {'Drachenkopf': ((1, .42, .10), (.75, .12, .01)), 'Drachenkiefer': ((1, .42, .10), (.75, .12, .01)), 'Vogel_Rumpf': ((1, .62, .16), (.70, .20, .02)), 'Vogel_FluegelR': ((1, .62, .16), (.70, .20, .02)), 'Vogel_FluegelL': ((1, .62, .16), (.70, .20, .02)),
     'Flutschlange': ((.25, .80, 1), (.02, .22, .42)), 'Delfin': ((.25, .80, 1), (.02, .22, .42)), 'Totenkopf': ((.62, 1, .22), (.08, .28, .01)), 'Seele': ((.66, .42, 1), (.20, .06, .48)), 'Windsichel': ((.72, .94, 1), (.08, .20, .28))}
for n, (c, e) in F.items():
    for p in (f'{M}/Modelle/ZW_{n}.glb', f'{BAU}/stufen/ZW_{n}_pc.glb'):
        if not os.path.exists(p): continue
        b = open(p, 'rb').read(); k = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + k]); z = 0
        for m in j['materials']:
            if 'Geist' in m.get('name', ''): m.setdefault('pbrMetallicRoughness', {}).update(baseColorFactor=[*c, 1], roughnessFactor=.45, metallicFactor=0); m['emissiveFactor'] = list(e); m.pop('emissiveTexture', None); z += 1
        q = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode(); q += b' ' * (-len(q) % 4); r = b[20 + k:]
        open(p, 'wb').write(struct.pack('<4sII', b'glTF', 2, 20 + len(q) + len(r)) + struct.pack('<I4s', len(q), b'JSON') + q + r)
    print(n, z, [m.get('name') for m in j['materials']])

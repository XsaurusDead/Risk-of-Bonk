"""GLB ohne Bilder: Verweise auf Texturen entfernen (das Spiel setzt die Stoffe des Kits ein). ohnebilder.py ein.glb aus.glb"""
import sys,json,struct
b=open(sys.argv[1],'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); rest=b[20+n:]
for k in ('images','textures','samplers'): j.pop(k,None)
def weg(d):
    for k in [k for k in d if k.endswith('Texture')]: d.pop(k)
    for v in d.values():
        if isinstance(v,dict): weg(v)
for m in j.get('materials',[]): weg(m)
t=json.dumps(j,separators=(',',':')).encode(); t+=b' '*(-len(t)%4); open(sys.argv[2],'wb').write(struct.pack('<4sII',b'glTF',2,20+len(t)+len(rest))+struct.pack('<I4s',len(t),b'JSON')+t+rest)

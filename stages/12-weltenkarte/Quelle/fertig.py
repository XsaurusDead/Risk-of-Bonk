"""Einzelmodelle in voller Fassung und Verzeichnis für Karte und Zauberbuch.  python3 fertig.py   (BAU, RW wie in ANLEITUNG.md; Bausteine: ../../11-sternenwerk/Quelle/karte.py und buch.py, Landschaften vorher mit landschaften.cjs nach $BAU/land)
Die Einzeldateien sind zum Ansehen (Eckenfarben, Clip „Idle“, beim Buch auch „Aufschlagen“). Im Spiel zeichnen sternenwerk.js, holomap.js und kodex.js dieselben Formen mit eigenem Shader."""
import os, sys, json, math, io
from PIL import Image, ImageFilter
HIER = os.path.dirname(os.path.abspath(__file__)); SW = os.path.join(HIER, '..', '..', '11-sternenwerk', 'Quelle'); BAU12 = os.environ['BAU']; os.environ['BAU'] = os.environ.get('BAU11', BAU12.replace('bau12', 'bau11')); sys.path.insert(0, SW)
import fertig as F11
from fertig import *
HIER = os.path.dirname(os.path.abspath(__file__)); F11.ST = ST = os.path.abspath(os.path.join(HIER, '..'))
F11.TITEL = {
 'Buch': ('Runenkodex', 'Zauberbuch', 'Gesteppter Lederband mit Goldecken, Rubinen, Saphir im Sternenkranz, Mondphasen, zwei Schließen, drei Lesezeichen und Bändchen', 'schlägt auf, Ringe drehen sich, das Bändchen schwingt'),
 'Buchwerk': ('Instrument der rechten Seite', 'Zauberbuch', 'Drei Glasröhren für Leben, Ausdauer und Mana mit Edelsteinzeichen, Phiolen für beide Tränke und eine Münze', 'Flüssigkeit schwappt, Zahnräder und Münze drehen sich, das Herz schlägt'),
 'Medaillon': ('Zauberfassung', 'Zauberbuch', 'Goldener Kranz um eine dunkle Emailschale; Steine und Schein nehmen die Farbe des Zaubers an', 'der Kranz dreht sich'),
 'Kartenring': ('Kartenring', 'Instrument der Karte', 'Goldener Ring mit Himmelsrichtungen, Edelsteinen und Nebeluhr, der die schwebende Landschaft hält', 'Ringe und Zeiger drehen sich, die Steine der Nebeluhr erlöschen nacheinander'),
 'Kartenschild': ('Namensschild', 'Instrument der Karte', 'Schild mit Schwingen für Ziel und Entfernung', 'klappt auf'), 'Kartentruhe': ('Truhe auf der Karte', 'Zeichen der Karte', 'Kleine Schatztruhe, offen oder geschlossen', 'schwebt und funkelt'),
 'Kartenfreund': ('Mitspieler auf der Karte', 'Zeichen der Karte', 'Kristall im Goldring für jeden Mitspieler', 'dreht sich'), 'Kartenich': ('Dein Platz', 'Zeichen der Karte', 'Pfeil aus Kristall, zeigt deine Blickrichtung', 'schwebt, sendet Wellen aus'),
 'Kartenstern': ('Zielstern', 'Zeichen der Karte', 'Stern über dem nächsten Ziel', 'dreht sich und pulsiert'), 'Kartenboss': ('Bosszeichen', 'Zeichen der Karte', 'Gehörnter Schädel mit Glutaugen über dem Platz des Bosses', 'schwebt, die Augen glühen')}
F11.ERSETZT = {'Buch': 'Herzblatt (altes Buch)', 'Buchwerk': 'gemalte Balken im alten Buch', 'Medaillon': 'gemalte Zauberplätze', 'Kartenring': 'flache Scheibe der alten Karte', 'Kartenschild': 'neu', 'Kartentruhe': 'gelber Punkt', 'Kartenfreund': 'farbiger Punkt', 'Kartenich': 'heller Punkt', 'Kartenstern': 'Lichtsäule', 'Kartenboss': 'roter Punkt'}
LAND = {1: ('Offenes Grasland', 'Weiler, Bauernhof, Turmruine, Teich, Steinkreis und das Lager des Waldriesen zwischen Hunderten Bäumen'), 2: ('Das Frostschloss', 'Gletschertal mit Eisbergen, Wehrdorf und dem Schloss auf seinem Berg'), 3: ('Die verlassene Kohlemine', 'Aufgeschnittener Fels mit allen Stollen, Gleisen, Lagern und der Halle des Wächters'), 4: ('Die versunkene Wüste', 'Pyramiden, Oase, Obelisken und Tempel im Sand der großen Höhle'), 5: ('Der Höllenschlund', 'Schollen und Basaltinseln im glühenden See, in der Mitte der Thron')}
def bild(G, im, art='JPEG'):
    """Bild in die Datei legen, gibt die Nummer der Textur zurück."""
    o = io.BytesIO(); im.save(o, art, **(dict(quality=90) if art == 'JPEG' else dict(optimize=True))); J = G.j
    while len(G.b) % 4: G.b.append(0)
    J['bufferViews'].append(dict(buffer=0, byteOffset=len(G.b), byteLength=o.getbuffer().nbytes)); G.b += o.getvalue(); J.setdefault('images', []).append(dict(bufferView=len(J['bufferViews']) - 1, mimeType='image/' + art.lower())); J.setdefault('samplers', [dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)]); J.setdefault('textures', []).append(dict(source=len(J['images']) - 1, sampler=0)); return len(J['textures']) - 1


DT = dict(Float32Array=np.float32, Int8Array=np.int8, Uint8Array=np.uint8, Int16Array=np.int16, Uint16Array=np.uint16, Uint32Array=np.uint32)


def rund(P, N, C, I, r):
    """Netz an einem Kreis abschneiden: Dreiecke am Rand teilen, was außen liegt, fällt weg, der Rest rückt auf den Kreis."""
    T = np.concatenate([P[I], N[I], C[I]], 2).astype(float); aus = []
    for _ in range(9):
        d = np.hypot(T[:, :, 0], T[:, :, 2]); lang = np.max(np.linalg.norm(T[:, [0, 1, 2], :3] - T[:, [1, 2, 0], :3], axis=2), 1); innen = (d <= r).all(1); weg = d.min(1) - lang > r; aus.append(T[innen]); T = T[~innen & ~weg]; k = np.max(np.linalg.norm(T[:, [0, 1, 2], :3] - T[:, [1, 2, 0], :3], axis=2), 1) < .012; f = T[k]; f = f[np.hypot(f[:, :, 0].mean(1), f[:, :, 2].mean(1)) <= r]; w = np.minimum(1, r / np.maximum(np.hypot(f[:, :, 0], f[:, :, 2]), 1e-9)); f[:, :, 0] *= w; f[:, :, 2] *= w; aus.append(f); T = T[~k]
        if not len(T): break
        a, b, c = T[:, 0], T[:, 1], T[:, 2]; ab, bc, ca = (a + b) / 2, (b + c) / 2, (c + a) / 2; T = np.concatenate([np.stack(q, 1) for q in ((a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca))])
    T = np.concatenate(aus).reshape(-1, 9); return T[:, :3].astype(np.float32), T[:, 3:6], T[:, 6:9], np.arange(len(T)).reshape(-1, 3)


def landschaft(e):
    kopf = json.load(open(f'{BAU12}/land/karte{e}.json')); X = {k: np.fromfile(f'{BAU12}/land/karte{e}_{k}.bin', DT[t]).reshape(-1, n) for k, (t, n) in kopf.items()}
    P = X['mini_position'].astype(np.float32); N = X['mini_normal'][:, :3] / 127.; C = (X['mini_aF'][:, :3] / 255.) ** 2; g = X['mini_aF'][:, 3:] / 255.; art = X['mini_aM'][:, 3] // 4000; I = X['mini_index'].reshape(-1, 3).astype(np.int64)
    Q = X['land_position'].astype(np.float32); QN = X['land_normal'][:, :3].astype(float); QN = QN / (127. if X['land_normal'].dtype == np.int8 else 1); d = np.hypot(Q[:, 0], Q[:, 2]); k = np.minimum(1, .414 / np.maximum(d, 1e-6)); UV = np.stack([Q[:, 0] * k / .84 + .5, Q[:, 2] * k / .84 + .5], 1); im = Image.fromarray(X['bild'].reshape(1024, 1024, 4)[:, :, :3].astype(np.uint8))
    seite = (np.abs(QN[:, 1]) < .35) & (d > .40); erde = {1: '#8a6a48', 2: '#bfe0ff', 3: '#6a5f56', 4: '#d8a868', 5: '#5a4038'}[e]; QC = np.ones((len(Q), 3)); QC[seite] = np.array(lin(erde)) * (.55 + .45 * np.clip(1 + Q[seite, 1:2] * 20, 0, 1)); QI = X['land_index'].reshape(-1, 3).astype(np.int64)
    if e == 3: Q, QN, QC, QI = rund(Q, QN, QC, QI, .4212); UV = Q[:, [0, 2]] * np.minimum(1, .412 / np.maximum(np.hypot(Q[:, 0], Q[:, 2]), 1e-6))[:, None] / .84 + .5   # Im Spiel schneidet der Shader die Platte rund
    G = kern.Glb(); J = G.j; tex = bild(G, im); J['materials'] = [dict(name='SW_Landschaft', pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.85)), dict(name='SW_Boden', doubleSided=True, pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.9, baseColorTexture=dict(index=tex))), dict(name='SW_Himmel', pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=1))]
    def netz(name, P, N, C, I, mat, pivot=(0, 0, 0), uv=None):
        u, inv = np.unique(I, return_inverse=True); n = N[u] / np.maximum(np.linalg.norm(N[u], axis=1, keepdims=True), 1e-6); n[np.linalg.norm(N[u], axis=1) < .1] = [0, 1, 0]; c = np.ones((len(u), 4)); c[:, :3] = np.clip(C[u], 0, 1); a = dict(POSITION=G.acc((P[u] - np.array(pivot, np.float32)).astype(np.float32), 'VEC3', 34962, mm=True), NORMAL=G.acc(n.astype(np.float32), 'VEC3', 34962), COLOR_0=G.acc((c * 65535).astype(np.uint16), 'VEC4', 34962, True))
        if uv is not None: a['TEXCOORD_0'] = G.acc(uv[u].astype(np.float32), 'VEC2', 34962)
        J['meshes'].append(dict(name=name, primitives=[dict(attributes=a, indices=G.acc(inv.astype(np.uint32).ravel(), 'SCALAR', 34963), material=mat)])); J['nodes'].append(dict(name=name, mesh=len(J['meshes']) - 1, translation=list(map(float, pivot)))); J['scenes'][0]['nodes'].append(len(J['nodes']) - 1); return len(J['nodes']) - 1
    F = I; A = art[F[:, 0]]; netz('SW_Land', Q, QN, QC, QI, 1, uv=UV); netz('SW_Bauten', P, N, C * (1 + 1.4 * g), F[(A < 2) | (A > 3)], 0); an = []
    if (A == 2).any(): an.append((netz('SW_Wolken', P, N, C, F[A == 2], 2), 40, 1))
    if (A == 3).any(): an.append((netz('SW_Voegel', P, N, C, F[A == 3], 0), 20, -1))
    if an:
        cl = dict(name='Idle', channels=[], samplers=[])
        for kn, T, v in an:
            t = np.linspace(0, 40, 41).astype(np.float32); w = v * t / T * 2 * np.pi; q = np.stack([0 * w, np.sin(w / 2), 0 * w, np.cos(w / 2)], 1).astype(np.float32); cl['samplers'].append(dict(input=G.acc(t, 'SCALAR', mm=True), output=G.acc(q, 'VEC4'), interpolation='LINEAR')); cl['channels'].append(dict(sampler=len(cl['samplers']) - 1, target=dict(node=kn, path='rotation')))
        J['animations'] = [cl]
    p = f'{ST}/Modelle/SW_Landschaft{e}.glb'; G.schreib(p); n = len(F) + len(QI); z = json.load(open(f'{BAU12}/zahlen.json')).get(str(e), {}) if os.path.exists(f'{BAU12}/zahlen.json') else {}; t, b = LAND[e]; print(p, n, os.path.getsize(p) // 1024, 'KB', flush=True)
    return dict(name=f'SW_Landschaft{e}', titel=t, gruppe='Landschaften', ersetzt='gemalte Karte', beschreibung=b, bewegung='Wolken ziehen' + (', Vögel kreisen' if (A == 3).any() else '') if an else 'baut sich beim Öffnen auf', clips=['Idle'] if an else [], dauer=dict(Idle=40.0) if an else {}, imSpiel=0, dreiecke=dict(einzeln=n, pc=n, quest=z.get('quest')), datei=f'Modelle/SW_Landschaft{e}.glb', kb=round(os.path.getsize(p) / 1024), min=np.minimum(P.min(0), Q.min(0)).round(3).tolist(), max=np.maximum(P.max(0), Q.max(0)).round(3).tolist(), einfaerbbar=False)


SB, SH = .152, .198; seite_z = lambda x: -.0016 - .0090 * np.exp(-np.abs(x) / .0105) - .0008 * (x / SB) ** 2
def lade(p):
    b = open(p, 'rb').read(); l = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + l]), b[28 + l:]


def dazu(G, pfad, eltern, name, ort, mass, farbe=None):
    """Eine fertige Einzeldatei als Kind an einen Knoten hängen, mit Bewegung. farbe: tönt die weißen Steine."""
    j, b = lade(pfad); J = G.j; DTC = {5126: 'f4', 5121: 'u1', 5123: 'u2', 5125: 'u4', 5122: 'i2', 5120: 'i1'}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4); ma = len(J['materials']); J['materials'] += j['materials']
    def lese(i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; n = NC[a['type']]; return np.frombuffer(b, DTC[a['componentType']], a['count'] * n, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, n) if n > 1 else np.frombuffer(b, DTC[a['componentType']], a['count'], v.get('byteOffset', 0) + a.get('byteOffset', 0)), a
    def kopie(i, ziel=None, ton=None):
        A, a = lese(i)
        if ton is not None: A = A.astype(float) / 65535; w = A[:, :3].min(1) > .80; A[w, :3] *= ton; A = (A * 65535).astype(np.uint16)
        return G.acc(A.copy(), a['type'], ziel, a.get('normalized', False), 'min' in a)
    kn = {}; n0 = len(J['nodes'])
    for i, n in enumerate(j['nodes']):
        n = dict(n)
        if 'mesh' in n:
            m = j['meshes'][n['mesh']]; J['meshes'].append(dict(name=name + '_' + m['name'], primitives=[dict(attributes={k: kopie(v, 34962, farbe if k == 'COLOR_0' else None) for k, v in q['attributes'].items()}, indices=kopie(q['indices'], 34963), material=q['material'] + ma) for q in m['primitives']])); n['mesh'] = len(J['meshes']) - 1
        n['name'] = name + '_' + n['name']
        if 'children' in n: n['children'] = [c + n0 for c in n['children']]
        J['nodes'].append(n)
    J['nodes'].append(dict(name=name, translation=[float(v) for v in ort], scale=[mass] * 3, children=[c + n0 for c in j['scenes'][0]['nodes']])); ich = len(J['nodes']) - 1; J['nodes'][eltern].setdefault('children', []).append(ich)
    for an in j.get('animations', []):
        zi = next(q for q in J['animations'] if q['name'] == an['name'])
        for c in an['channels']: s = an['samplers'][c['sampler']]; zi['samplers'].append(dict(input=kopie(s['input']), output=kopie(s['output']), interpolation=s.get('interpolation', 'LINEAR'))); zi['channels'].append(dict(sampler=len(zi['samplers']) - 1, target=dict(node=c['target']['node'] + n0, path=c['target']['path'])))
    return ich


def buch(pfad):
    """Zur Einzeldatei des Buchs kommen Pergamentseiten mit Schrift (buchtext.cjs), Fassungen, Runen, Instrument und der Clip „Aufschlagen“."""
    j, b = lade(pfad); G = kern.Glb(); G.j = j; G.b = bytearray(b); J = j; kn = {n['name'].split('_')[-1]: i for i, n in enumerate(J['nodes'])}; wurzel = J['scenes'][0]['nodes'][0] if 'Welt' not in kn else kn['Welt']; PL = np.array([-.011, 0, -.012]); W = Image.open(f'{os.environ["RW"]}/v2/assets/buchseite.webp').convert('RGB'); w, h = W.width // 2, W.height; R = json.load(open(f'{BAU12}/buch/runen.json'))
    mats = []
    for s in (0, 1):
        pe = W.crop((0, 0, w, h)); mk = W.crop((w, 0, 2 * w, h)).split()[0].point(lambda v: 0 if v < 64 else min(255, (v - 64) * 2)); pe = Image.composite(Image.new('RGB', (w, h), (196, 142, 58)), pe, mk)
        if s == 0: pe = pe.transpose(Image.FLIP_LEFT_RIGHT)
        tx = Image.open(f'{BAU12}/buch/seite{s}.png').convert('RGBA'); pe = pe.resize(tx.size, Image.LANCZOS); pe.paste(tx, (0, 0), tx); J['materials'].append(dict(name=f'SW_Seite{s}', doubleSided=True, pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.9, baseColorTexture=dict(index=bild(G, pe))))); mats.append(len(J['materials']) - 1)
    for s, el in ((0, kn['DeckelL']), (1, wurzel)):
        n = 27; q = np.linspace(0, 1, n) ** 1.35; d = q * SB; z = -.0106 + .0090 * (1 - np.exp(-d / .0105)) - .0008 * q ** 2 + .0002; vz = -1 if s == 0 else 1; P = np.array([[vz * d[i], (y - .5) * SH, z[i]] for i in range(n) for y in (0, 1)]); sl = np.gradient(z, d); N = np.array([[-vz * sl[i], 0, 1] for i in range(n) for _ in (0, 1)]); N /= np.linalg.norm(N, axis=1, keepdims=True); UV = np.array([[q[i] if s else 1 - q[i], 1 - y] for i in range(n) for y in (0, 1)]); F = []
        for i in range(n - 1): a = i * 2; f = [[a, a + 2, a + 1], [a + 2, a + 3, a + 1]]; F += f if s else [x[::-1] for x in f]
        a = dict(POSITION=G.acc((P - (PL if s == 0 else 0)).astype(np.float32), 'VEC3', 34962, mm=True), NORMAL=G.acc(N.astype(np.float32), 'VEC3', 34962), TEXCOORD_0=G.acc(UV.astype(np.float32), 'VEC2', 34962)); J['meshes'].append(dict(name=f'SW_Seite{s}', primitives=[dict(attributes=a, indices=G.acc(np.array(F, np.uint32).ravel(), 'SCALAR', 34963), material=mats[s])])); J['nodes'].append(dict(name=f'SW_Seite{s}', mesh=len(J['meshes']) - 1)); J['nodes'][el].setdefault('children', []).append(len(J['nodes']) - 1)
    auf_ = [dazu(G, f'{ST}/Modelle/SW_Buchwerk.glb', wurzel, 'Instrument', (.076, -.006, seite_z(.076) + .0004), .93)]; A = np.array(R['A']).reshape(-1, 4); P = np.array(R['P']).reshape(-1, 3); N = np.array(R['N']).reshape(-1, 3); I = np.array(R['I']).reshape(-1, 3); J['materials'].append(dict(name='SW_Runen', pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=1), extensions={'KHR_materials_unlit': {}})); mr = len(J['materials']) - 1
    for i in range(6):
        x, y, g = -.076 + (.0325 if i % 2 else -.0325), .0550 - i // 2 * .0490, .74; fa = np.array(R['farbe'][i]); k = dazu(G, f'{ST}/Modelle/SW_Medaillon.glb', kn['DeckelL'], f'Fassung{i + 1}', np.array([x, y, seite_z(x) + .0003]) - PL, g, np.minimum(1, fa * 1.1 + .05)); auf_.append(k); T = I[A[I[:, 0], 0] == i]; u, inv = np.unique(T, return_inverse=True); q = P[u].copy(); q[:, 2] += np.where(A[u, 2] == 1, .0030, .0088); c = np.ones((len(u), 4)); c[:, :3] = np.where(A[u, 2:3] == 2, 1, fa * .9 + .08); NU = N[u].copy(); NU[np.linalg.norm(NU, axis=1) < 1e-6] = [0, 0, 1]; NU /= np.linalg.norm(NU, axis=1, keepdims=True)
        a = dict(POSITION=G.acc(q.astype(np.float32), 'VEC3', 34962, mm=True), NORMAL=G.acc(NU.astype(np.float32), 'VEC3', 34962), COLOR_0=G.acc((np.clip(c, 0, 1) * 65535).astype(np.uint16), 'VEC4', 34962, True)); J['meshes'].append(dict(name=f'SW_Rune{i + 1}', primitives=[dict(attributes=a, indices=G.acc(inv.astype(np.uint32).ravel(), 'SCALAR', 34963), material=mr)])); J['nodes'].append(dict(name=f'SW_Rune{i + 1}', mesh=len(J['meshes']) - 1)); J['nodes'][k]['children'].append(len(J['nodes']) - 1)
    sm = lambda a, c, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (c - a), 0, 1)); t = np.linspace(0, 6, 91).astype(np.float32); auf = sm(.4, 1.5, t) * (1 - sm(4.6, 5.5, t)); kl = sm(0, .35, t) * (1 - sm(5.5, 5.9, t)); cl = dict(name='Aufschlagen', channels=[], samplers=[]); zeit = G.acc(t, 'SCALAR', mm=True)
    def spur(k, pfad_, W_, typ): cl['samplers'].append(dict(input=zeit, output=G.acc(W_.astype(np.float32), typ), interpolation='LINEAR')); cl['channels'].append(dict(sampler=len(cl['samplers']) - 1, target=dict(node=k, path=pfad_)))
    for n, w in (('Ruecken', (1 - auf) * np.pi / 2), ('DeckelL', (1 - auf) * np.pi / 2), ('Schliesse1', kl * 1.95), ('Schliesse2', kl * 1.95)): spur(kn[n], 'rotation', np.stack([0 * w, np.sin(w / 2), 0 * w, np.cos(w / 2)], 1), 'VEC4')
    for i, k in enumerate(auf_): q = np.maximum(.001, sm(1.3 + i * .06, 1.75 + i * .06, t) * (1 - sm(4.2, 4.6, t))) * J['nodes'][k]['scale'][0]; spur(k, 'scale', np.stack([q, q, q], 1), 'VEC3')
    J['animations'].insert(0, cl); G.schreib(pfad); return 6.0, sum(J['accessors'][q['indices']]['count'] for m in J['meshes'] for q in m['primitives']) // 3


if __name__ == '__main__':
    A = [F11.einzel(n) for n in F11.TITEL]; os.environ['BAU'] = BAU12; b = A[0]; b['clips'].insert(0, 'Aufschlagen'); da, b['dreiecke']['einzeln'] = buch(f'{ST}/{b["datei"]}'); b['dauer'] = dict(Aufschlagen=da, **b['dauer']); b['kb'] = round(os.path.getsize(f'{ST}/{b["datei"]}') / 1024); A = [landschaft(e) for e in LAND] + A
    for m in A: m['bewegung'] = m['bewegung'][:1].upper() + m['bewegung'][1:]; m['imSpiel'] = None
    json.dump(dict(paket='Weltenkarte und Runenkodex', fuer='Runenwächter 2, Holo-Karte und Buch in der linken Hand', einheiten='Meter, Y oben, Vorderseite +Z', modelle=A), open(f'{ST}/manifest.json', 'w'), ensure_ascii=False, indent=1); print(len(A), 'Modelle', sum(m['dreiecke']['einzeln'] for m in A), 'Dreiecke')

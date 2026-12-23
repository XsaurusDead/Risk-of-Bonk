"""Verzeichnis, Kacheln, Katalog und Galerie-Ansicht der Schatzkammer. Danach: python3 werkstatt/doku.py <Ordner> seite readme
  python3 doku16.py <Spielkopie> <Bildtafel.jpg>     (Bildtafel: tools/fund.cjs mit OHNE=1, 6 je Zeile, Reihenfolge wie „gruppen“ in doku.json)"""
import sys, os, json, re, struct
from PIL import Image, ImageDraw, ImageFont
HIER = os.path.dirname(os.path.abspath(__file__)); ST = os.path.dirname(HIER); BAU = os.environ['BAU']; RW, TAFEL = sys.argv[1:3]
B = json.load(open(f'{BAU}/bau.json')); D = json.load(open(f'{HIER}/doku.json')); G = D['gruppen']; alle = [(g, n) for g, l in G.items() for n in l]; M = []
def dauer(p): b = open(p, 'rb').read(); j = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]]); return {a['name']: round(max(j['accessors'][s['input']]['max'][0] for s in a['samplers']), 2) for a in j['animations']}
for g, n in alle:
    b = B[n]; p = f'Modelle/SK_{n}.glb'; cl = dauer(f'{ST}/{p}'); v = b['voll']
    M.append(dict(name=f'SK_{n}', titel=b['de'], gruppe=g, ersetzt=n, beschreibung=b['note'], bewegung=D['bewegung'][n], clips=list(cl), dauer=cl, imSpiel=0, dreiecke=dict(einzeln=v['tri'], pc=b['pc']['tri'], quest=b['q']['tri']), datei=p, kb=round(os.path.getsize(f'{ST}/{p}') / 1024), min=v['min'], max=v['max'], einfaerbbar=False))
import stage; json.dump(dict(paket=stage.TITEL, fuer=D['fuer'], einheiten='Meter; gespeichert mit -Z nach oben (das Spiel und die Galerie drehen um 90 Grad um X, dann ist +Y oben)', modelle=M), open(f'{ST}/manifest.json', 'w'), ensure_ascii=False, indent=1)
I = Image.open(TAFEL).convert('RGB'); N = I.width // 6; K = lambda i: I.crop((i % 6 * N, i // 6 * N, i % 6 * N + N, i // 6 * N + N)); sp = 12; T = Image.new('RGB', (sp * 160, -(-len(M) // sp) * 128), '#17395a')
for i in range(len(M)): T.paste(K(i).resize((128, 128), Image.LANCZOS), (i % sp * 160 + 16, i // sp * 128))
os.makedirs(f'{ST}/Bilder', exist_ok=True); T.save(f'{ST}/Bilder/kacheln.jpg', quality=86)
F = lambda s, b='-Bold': ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/DejaVuSans{b}.ttf', s); w = 330; sp = 6; C = Image.new('RGB', (sp * w + 32, 30 + sum(58 + -(-len(l) // sp) * (w + 38) for l in G.values())), D['farben']['bg']); Z = ImageDraw.Draw(C); y = 12; i = 0; tit = {m['name'][3:]: m['titel'] for m in M}
for g, l in G.items():
    Z.text((18, y + 4), g, D['farben']['ink'], font=F(32)); y += 54
    for j, n in enumerate(l): x = 16 + j % sp * w; yy = y + j // sp * (w + 38); C.paste(K(i).resize((w - 8, w - 8), Image.LANCZOS), (x + 4, yy)); Z.text((x + 8, yy + w - 2), tit[n], D['farben']['ink'], font=F(20, '')); i += 1
    y += -(-len(l) // sp) * (w + 38) + 4
C.save(f'{ST}/Katalog.jpg', quality=88, optimize=True); print('Katalog', C.size, len(M))
# Ansicht mit den Shadern aus dem Spiel
s = open(f'{RW}/v2/js/staebe.js').read(); a = s[s.index('// Kachelbares Rauschen'):s.index('// ================================================================ Funken an der Spitze')].replace('export ', ''); satt = re.search(r'(export )?const satt = .*', s)[0].replace('export ', ''); h = open(f'{RW}/v2/js/haende.js').read(); i = h.index('export function kleidstoff('); ks = h[i:h.index('\n}\n', i) + 3].replace('export ', '')
open(f'{HIER}/ansicht.js', 'w').write('''// Aus v2/js/staebe.js und haende.js übernommen (doku16.py), damit die Modelle hier so leuchten wie im Spiel
const ansicht = (() => {
''' + a + satt + '\n' + ks + '''
const u = { zeit: { value: 0 }, uLade: { value: 0 }, uStoss: { value: 0 }, uMisch: { value: 0 }, uWelle: { value: 9 }, uFarbe: { value: new THREE.Color() }, uGrund: { value: new THREE.Color() }, uTuch: { value: new THREE.Color('#3a3f9e') }, uZier: { value: new THREE.Color('#c8862a') } }, Q = new THREE.Quaternion(); let stoffe = [], dreher = []; const FARBE = ''' + json.dumps({f'SK_{n}': B[n]['farbe'] for _, n in alle}) + ''';
return { schwebt: (m) => !/Robe/.test(m.name),
  an(o, m) { if (!scene.background) { const c = document.createElement('canvas'), g = c.getContext('2d'); c.width = c.height = 256; const f = g.createRadialGradient(128, 110, 6, 128, 128, 170); f.addColorStop(0, '#3c4c92'); f.addColorStop(.5, '#1d2752'); f.addColorStop(1, '#0a0e22'); g.fillStyle = f; g.fillRect(0, 0, 256, 256); scene.background = new THREE.CanvasTexture(c); scene.background.colorSpace = THREE.SRGBColorSpace; }
    const kleid = /Hand|Robe|Oberarm|Guertel/.test(m.name); satt(u.uGrund.value, kleid ? '#6ab0ff' : m.name === 'SK_Strahl' ? '#ffb030' : FARBE[m.name]); u.uFarbe.value.copy(u.uGrund.value); u.uMisch.value = m.name === 'SK_Strahl' ? 1 : 0; for (const s of stoffe) s.dispose(); let map = null, rel = null; o.traverse(q => { if (q.isMesh && q.material.map) { map = q.material.map; rel = q.material.normalMap; } }); if (map) { o.userData.b = [map, rel]; } else if (o.userData.b) [map, rel] = o.userData.b; const F = kleid ? kleidstoff(map, rel, u) : flaeche(map, rel, u), L = licht(u); stoffe = [F, L]; dreher = []; o.traverse(q => { if (q.isMesh) { const li = /Licht/.test(q.userData.stoff ??= q.material.name); q.material = li ? L : F; if (li) q.renderOrder = 6; } const d = q.userData.dreh; if (d) dreher.push({ q, ax: new THREE.Vector3(d[0], d[1], d[2]), v: d[3], w: 0, alt: q.quaternion.clone() }); }); o.rotation.x = Math.PI / 2; o.updateMatrixWorld(true); },
  takt(dt) { u.zeit.value += dt; for (const d of dreher) { d.w = (d.w + d.v * dt) % 1; if (!d.q.quaternion.equals(d.neu || d.q.quaternion)) d.alt.copy(d.q.quaternion); d.q.quaternion.copy(d.alt).multiply(Q.setFromAxisAngle(d.ax, d.w * Math.PI * 2)); (d.neu ||= new THREE.Quaternion()).copy(d.q.quaternion); } } }; })();
''')

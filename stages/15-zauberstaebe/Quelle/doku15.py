"""Verzeichnis, Kacheln, Katalog und Galerie-Ansicht der Stäbe. Danach: python3 werkstatt/doku.py <Ordner> seite readme
  python3 doku15.py <Spielkopie> <Bildtafel.png>     (Bildtafel: tools/bilder.cjs, 8 je Zeile, Reihenfolge Stäbe, Anhänger, Spuren)"""
import sys, os, json, re, struct
from PIL import Image, ImageDraw, ImageFont
HIER = os.path.dirname(os.path.abspath(__file__)); ST = os.path.dirname(HIER); BAU = os.environ['BAU']; RW, TAFEL = sys.argv[1:3]
B = json.load(open(f'{BAU}/bau.json')); D = json.load(open(f'{HIER}/doku.json')); js = open(f'{RW}/v2/js/progress.js').read()
def ids(n): a = js[js.index(f'export const {n} = ['):]; return a[:a.index('\n];')]
W = ids('WANDS'); staebe = [m[1] for m in re.finditer(r"model: 'Stab_(\w+)'", W) ] + [m[1] for m in re.finditer(r"\['\w+', '(\w+)', \['\w+', \d\], 0x", W)]; anh = ['A_' + m[1] for m in re.finditer(r"\bI\('(\w+)',", ids('CHARMS'))] + ['A_kr_' + m[1] for m in re.finditer(r"\['(\w+)', '\w+', 0x\w+\]", js[js.index('const ELS'):js.index('const ELS') + 400])]
print(len(staebe), len(anh)); M = []
def dauer(p): b = open(p, 'rb').read(); j = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]]); return {a['name']: round(max(j['accessors'][s['input']]['max'][0] for s in a['samplers']), 2) for a in j['animations']}
for n in staebe + anh:
    b = B[n]; p = f'Modelle/ZS_{n}.glb'; cl = dauer(f'{ST}/{p}'); v = b['voll']; hoch = lambda q: [q[0], -q[2], q[1]]   # aufrecht gestellt
    M.append(dict(name=f'ZS_{n}', titel=b['de'], gruppe='Zauberstäbe' if b['art'] == 'Stab' else 'Anhänger', ersetzt=n, beschreibung=b['note'], bewegung=D['bewegung'][b['art']], clips=list(cl), dauer=cl, imSpiel=0, dreiecke=dict(einzeln=v['tri'], pc=b['pc']['tri'], quest=b['q']['tri']), datei=p, kb=round(os.path.getsize(f'{ST}/{p}') / 1024), min=v['min'], max=v['max'], einfaerbbar=False))
import stage; json.dump(dict(paket=stage.TITEL, fuer=D['fuer'], einheiten='Meter; Spitze zeigt nach -Z, +Y ist oben in der Hand; Ursprung in der Faust. Anhänger: Ursprung in der Öse, hängen nach +Z', modelle=M), open(f'{ST}/manifest.json', 'w'), ensure_ascii=False, indent=1)
I = Image.open(TAFEL).convert('RGB'); N = I.width // 8; K = lambda i: I.crop((i % 8 * N, i // 8 * N, i % 8 * N + N, i // 8 * N + N)); sp = 12; T = Image.new('RGB', (sp * 160, -(-len(M) // sp) * 128), '#081428')
for i in range(len(M)): T.paste(K(i).resize((128, 128), Image.LANCZOS), (i % sp * 160 + 16, i // sp * 128))
os.makedirs(f'{ST}/Bilder', exist_ok=True); T.save(f'{ST}/Bilder/kacheln.jpg', quality=86)
F = lambda s, b='-Bold': ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/DejaVuSans{b}.ttf', s); spur = [m[1] for m in re.finditer(r"I\('\w+', '([^']+)'", ids('TRAILS'))]; G = [('Zauberstäbe', [B[n]['de'] for n in staebe]), ('Anhänger', [B[n]['de'] for n in anh]), ('Leuchtspuren', spur)]; w = 236; C = Image.new('RGB', (8 * w + 32, 30 + sum(58 + -(-len(l) // 8) * (w + 34) for _, l in G)), D['farben']['bg']); Z = ImageDraw.Draw(C); y = 12; i = 0
for g, l in G:
    Z.text((18, y + 4), g, D['farben']['ink'], font=F(30)); y += 54
    for j, t in enumerate(l): x = 16 + j % 8 * w; yy = y + j // 8 * (w + 34); C.paste(K(i).resize((w - 8, w - 8), Image.LANCZOS), (x + 4, yy)); Z.text((x + 8, yy + w - 4), t, D['farben']['ink'], font=F(17, '')); i += 1
    y += -(-len(l) // 8) * (w + 34) + 4
C.save(f'{ST}/Katalog.jpg', quality=88, optimize=True); print('Katalog', C.size)
# Ansicht mit dem Shader aus dem Spiel
s = open(f'{RW}/v2/js/staebe.js').read(); a = s[s.index('// Kachelbares Rauschen'):s.index('// ================================================================ Funken an der Spitze')].replace('export function', 'function'); satt = re.search(r'const satt = .*', s)[0]
open(f'{HIER}/ansicht.js', 'w').write('''// Aus v2/js/staebe.js übernommen (doku15.py), damit Stab und Anhänger hier so leuchten wie im Spiel
const ansicht = (() => {
''' + a + satt + '''
const u = { zeit: { value: 0 }, uLade: { value: 0 }, uStoss: { value: 0 }, uMisch: { value: 0 }, uWelle: { value: 9 }, uFarbe: { value: new THREE.Color() }, uGrund: { value: new THREE.Color() } }; let stoffe = []; const FARBE = ''' + json.dumps({f'ZS_{n}': B[n]['farbe'] for n in staebe + anh}) + ''';
return { schwebt: (m) => m.gruppe === 'Anhänger',
  an(o, m) { if (!scene.background) { const c = document.createElement('canvas'), g = c.getContext('2d'); c.width = c.height = 256; const f = g.createRadialGradient(128, 110, 6, 128, 128, 170); f.addColorStop(0, '#2f6a86'); f.addColorStop(.5, '#17395a'); f.addColorStop(1, '#081226'); g.fillStyle = f; g.fillRect(0, 0, 256, 256); scene.background = new THREE.CanvasTexture(c); scene.background.colorSpace = THREE.SRGBColorSpace; }   // deckender Grund, sonst stehen um leuchtende Teile dunkle Ränder
    satt(u.uGrund.value, FARBE[m.name]); u.uFarbe.value.copy(u.uGrund.value); u.uLade.value = 0; for (const s of stoffe) s.dispose(); let map = null, rel = null; o.traverse(q => { if (q.isMesh && q.material.map) { map = q.material.map; rel = q.material.normalMap; } }); if (map) { o.userData.b = [map, rel]; } else if (o.userData.b) [map, rel] = o.userData.b; const F = flaeche(map, rel, u), L = licht(u); stoffe = [F, L]; o.traverse(q => { if (q.isMesh) { const li = /Licht/.test(q.userData.stoff ??= q.material.name); q.material = li ? L : F; if (li) q.renderOrder = 6; } }); o.rotation.x = Math.PI / 2; o.updateMatrixWorld(true); },
  takt(dt, clip) { u.zeit.value += dt; const z = clip === 'Ladung' ? 1 : clip === 'Zeichnen' ? .5 : clip === 'Wirken' ? .8 : 0; u.uLade.value += (z - u.uLade.value) * Math.min(1, dt * 5); } }; })();
''')

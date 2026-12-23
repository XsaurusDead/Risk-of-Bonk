"""Verzeichnis, Kacheln und Katalog über alle sechs Welten. Danach: python3 werkstatt/doku.py <Ordner> seite readme
  S=<Arbeitsordner> python3 doku17.py [manifest] [kacheln]      S/bau17/b/<welt>/ enthält bau.json, kreaturen.json, stufen/ und kreaturen/"""
import sys, os, json, struct, subprocess, glob
HIER = os.path.dirname(os.path.abspath(__file__)); ST = os.path.dirname(HIER); S = os.environ['S']; D = json.load(open(f'{HIER}/doku.json')); PFX = dict(schloss='MO', wiese='MH', schnee='RK', mine='EH', wueste='DG', hoelle='GT')
sys.path[:0] = [os.path.join(HIER, '..', '..', 'werkstatt')]
def dauer(p): b = open(p, 'rb').read(); j = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]]); return {a['name']: round(max(j['accessors'][s['input']]['max'][0] for s in a['samplers']), 2) for a in j.get('animations', [])}
def kasten(p):
    b = open(p, 'rb').read(); j = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]]); A = [j['accessors'][q['attributes']['POSITION']] for m in j['meshes'] for q in m['primitives']]
    return [round(min(a['min'][i] for a in A), 4) for i in range(3)], [round(max(a['max'][i] for a in A), 4) for i in range(3)]
LISTE = "import sys,os,json,glob,importlib;q=sys.argv[1];sys.path.insert(0,q);import stage,teile;[importlib.import_module(os.path.basename(f)[:-3]) for f in sorted(glob.glob(q+'/m_*.py'))];print('@@'+json.dumps({n:(e['de'],e['note']) for n,e in teile.REG.items()}))"
def manifest():
    M = []
    for w, titel in D['welten']:
        B = json.load(open(f'{S}/bau17/b/{w}/bau.json')); K = json.load(open(f'{S}/bau17/b/{w}/kreaturen.json')); a = subprocess.run([sys.executable, '-c', LISTE, f'{HIER}/{w}'], capture_output=True, text=True); assert '@@' in a.stdout, a.stderr[-900:]; R = json.loads(a.stdout.split('@@')[1])
        for n, k in K.items():
            p = f'Modelle/Kreaturen/{n}.glb'; cl = dauer(f'{ST}/{p}'); f = k['fassungen']; M.append(dict(name=n, titel=k['de'], gruppe=titel, beschreibung=D['tiere'][n], bewegung=f'{len(cl)} Bewegungen', clips=list(cl), dauer=cl, imSpiel=0, dreiecke=dict(einzeln=f['voll']['tri'], pc=f['pc']['tri'], quest=f['q']['tri']), datei=p, kb=round(os.path.getsize(f'{ST}/{p}') / 1024), kreatur=True, einfaerbbar=False, welt=w, min=kasten(f'{ST}/{p}')[0], max=kasten(f'{ST}/{p}')[1]))
        for n, b in B.items():
            de, note = R[n]; p = f'Modelle/{PFX[w]}_{n}.glb'; cl = dauer(f'{ST}/{p}'); M.append(dict(name=f'{PFX[w]}_{n}', titel=de, gruppe=titel, ersetzt=n, beschreibung=note, bewegung='', clips=list(cl), dauer=cl, imSpiel=0, dreiecke=dict(einzeln=b['tri']['voll'], pc=b['tri'].get('pc'), quest=b['tri'].get('q')), datei=p, kb=round(os.path.getsize(f'{ST}/{p}') / 1024), min=b['min'], max=b['max'], einfaerbbar=False, welt=w))
    json.dump(dict(paket='Lebendige Welten', fuer=D['fuer'], einheiten='Meter, Y oben, Vorderseite +Z', modelle=M), open(f'{ST}/manifest.json', 'w'), ensure_ascii=False, indent=1)
    print(len(M), 'Modelle', sum(bool(m['clips']) for m in M), 'animiert', sum(m['dreiecke']['einzeln'] for m in M), 'Dreiecke; ohne Text', [m['name'] for m in M if not m['beschreibung']], 'Tiere', sum(bool(m.get('kreatur')) for m in M))
def kacheln():
    from PIL import Image, ImageDraw, ImageFont
    M = json.load(open(f'{ST}/manifest.json'))['modelle']; w, h = 480, 384; T = {}
    GRUND = dict(schloss=(0x4a3a5e, 0x6b5238), wiese=(0xa8d6d9, 0x6f9a4e), schnee=(0x9fc4de, 0xdfeaf2), mine=(0x2f3a46, 0x4a4038), wueste=(0xf0c890, 0xd09a5c), hoelle=(0x5a2c2c, 0x33262c))
    for welt, _ in D['welten']:
        L = [m for m in M if m['welt'] == welt]; items = []
        for m in L:
            n = m['name'] if m.get('kreatur') else m['ersetzt']; o = dict(url=f'/m/{m["datei"]}' if m.get('kreatur') else f"/b/stufen/{m['name']}_pc.glb", dir=[.6, .32, 1], bg=GRUND[welt][0], boden=GRUND[welt][1], zoom=1.0)
            if not m.get('kreatur'):
                lo, hi = m['min'], m['max']; g = [b - a for a, b in zip(lo, hi)]
                if g[1] > .8 * sum(q * q for q in g) ** .5: o['zoom'] = .92
                if -lo[1] > .25 * g[1]: o['floor'] = False
                if not os.path.exists(f'{S}/bau17/b/{welt}/stufen/{m["name"]}_pc.glb'): o['url'] = '/m/' + m['datei']
            else: o.update(clip='Idle', t=.3)
            o.update(D.get('ansicht', {}).get(n, {})); items.append(o)
        j = f'{S}/tools/.k17{welt}.json'; json.dump(items, open(j, 'w')); aus = f'{S}/bau17/b/{welt}/kacheln.png'
        a = subprocess.run([f'{S}/tools/schwer.sh', 'bild', 'node', 'tools/wiese.cjs', j, aus, '6', str(w), str(h)], cwd=S, env={**os.environ, 'LAB': '0', 'M': ST, 'B': f'{S}/bau17/b/{welt}'}, capture_output=True, text=True); print(welt, (a.stdout + a.stderr).strip().splitlines()[-1][:200]); assert a.returncode == 0
        I = Image.open(aus).convert('RGB')
        for i, m in enumerate(L): T[m['name']] = I.crop((i % 6 * w, i // 6 * h, i % 6 * w + w, i // 6 * h + h))
    sp = 12; K = Image.new('RGB', (sp * 160, -(-len(M) // sp) * 128), D['farben']['feld'])
    for i, m in enumerate(M): K.paste(T[m['name']].resize((160, 128), Image.LANCZOS), (i % sp * 160, i // sp * 128))
    os.makedirs(f'{ST}/Bilder', exist_ok=True); K.save(f'{ST}/Bilder/kacheln.jpg', quality=86)
    F = lambda s, b='-Bold': ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/DejaVuSans{b}.ttf', s); w2, h2, sp = 270, 216, 8; G = [(t, [m for m in M if m['gruppe'] == t]) for _, t in D['welten']]; C = Image.new('RGB', (sp * w2 + 32, 24 + sum(58 + -(-len(l) // sp) * (h2 + 34) for _, l in G)), D['farben']['bg']); Z = ImageDraw.Draw(C); y = 10
    for t, l in G:
        Z.text((18, y + 4), t, D['farben']['ink'], font=F(30)); y += 52
        for i, m in enumerate(l):
            x = 16 + i % sp * w2; yy = y + i // sp * (h2 + 34); C.paste(T[m['name']].resize((w2 - 6, h2), Image.LANCZOS), (x + 3, yy)); s = m['titel']; f = F(17, '')
            while Z.textlength(s, font=f) > w2 - 12: s = s.rstrip('…')[:-1].rstrip() + '…'
            Z.text((x + 6, yy + h2 + 4), s, D['farben']['ink'], font=f)
        y += -(-len(l) // sp) * (h2 + 34) + 6
    C.save(f'{ST}/Katalog.jpg', quality=86, optimize=True); print('Katalog', C.size, os.path.getsize(f'{ST}/Katalog.jpg') // 1024, 'KB')
for f in sys.argv[1:] or ('manifest', 'kacheln'): globals()[f]()

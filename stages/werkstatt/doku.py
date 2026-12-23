"""Verzeichnis, Kacheln, Katalog, Galerie und README einer Stage schreiben.
  python3 doku.py <Stage-Ordner> [manifest] [kacheln] [seite] [readme]    (ohne Angabe alles; BAU und Werkzeuge wie in ANLEITUNG.md)
Texte und Farben stehen in Quelle/doku.json der Stage, Beschreibungen kommen aus den Notizen am Modell (note) oder aus doku.json „texte“."""
import sys, os, json, glob, importlib, subprocess, struct
HIER = os.path.dirname(os.path.abspath(__file__)); ST = os.path.abspath(sys.argv[1]); sys.path[:0] = [HIER, os.path.join(ST, 'Quelle')]
S = os.environ.get('S', '/tmp/claude-0/s/770833075347/scratchpad'); BAU = os.environ.get('BAU', os.path.join(ST, 'Bau'))
import stage, teile
D = json.load(open(f'{ST}/Quelle/doku.json')); PFX = stage.PFX; nf = lambda n: f'{n:,}'.replace(',', '.') if n else '–'
BEW = {'wind': 'Wiegt sich im Wind', 'tuch': 'Stoff weht', 'starr': 'Teile bewegen sich', 'flackern': 'Flammen flackern', 'funken': 'Funken steigen', 'leuchten': 'Leuchtet pulsierend'}


def clips_dauer(p):
    b = open(p, 'rb').read(); j = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]]); return {a['name']: round(max(j['accessors'][s['input']]['max'][0] for s in a['samplers']), 2) for a in j.get('animations', [])}


def manifest():
    for f in sorted(glob.glob(f'{ST}/Quelle/m_*.py')): importlib.import_module(os.path.basename(f)[:-3])
    B = json.load(open(f'{BAU}/bau.json')); K = json.load(open(f'{BAU}/kreaturen.json')) if os.path.exists(f'{BAU}/kreaturen.json') else {}; T = D.get('texte', {}); Z = {}
    if D.get('zaehlung') and os.path.exists(D['zaehlung'].replace('$S', S)):
        z = json.load(open(D['zaehlung'].replace('$S', S)))
        for s in z.values():
            for n, c in s['z'].items():
                k = n.split('_', 1)[1] if n.split('_')[0] in D.get('altvorsatz', []) else n
                if not k.endswith(('_fern', '_mittel')): Z.setdefault(k, []).append(c)
        Z = {k: round(sum(v) / len(z)) for k, v in Z.items()}
    aus = []; reihe = D.get('gruppen') or list(dict.fromkeys(e['gruppe'] for e in teile.REG.values()))
    for g in reihe:
        for n, e in teile.REG.items():
            if e['gruppe'] != g or n not in B or n in D.get('weglassen', []): continue
            p = f"{ST}/Modelle/{PFX}_{n}.glb"
            if not os.path.exists(p): continue
            b = B[n]; cl = clips_dauer(p); note = T.get(n, e['note']); aus.append(dict(name=f'{PFX}_{n}', titel=e['de'], gruppe=g, ersetzt=e['ersetzt'] or n, beschreibung=note, bewegung=D.get('bewegung', {}).get(n) or ', '.join(dict.fromkeys(BEW.get(a, '') for a in b['arten'] if a in BEW and a != 'starr')) if cl else '', clips=list(cl), dauer=cl, imSpiel=Z.get(n, 0),
                dreiecke=dict(einzeln=b['tri']['voll'], pc=b['tri'].get('pc'), quest=b['tri'].get('q')), datei=f'Modelle/{PFX}_{n}.glb', kb=round(os.path.getsize(p) / 1024), min=b['min'], max=b['max'], einfaerbbar=n in D.get('einfaerbbar', [])))
    for n in D.get('kreaturen') or list(K):
        k = K[n]; f = k['fassungen']; p = f'{ST}/Modelle/Kreaturen/{n}.glb'; cl = clips_dauer(p)
        aus.append(dict(name=n, titel=k['de'], gruppe={'Boss': 'Endgegner', 'Tier': 'Tiere', 'Kleintier': 'Kleintiere'}.get(k['art'], k['art']), beschreibung=T.get(n, ''), bewegung=f'{len(cl)} Bewegungen', clips=list(cl), dauer=cl, imSpiel=0, dreiecke=dict(einzeln=f['voll']['tri'], pc=f['pc']['tri'], quest=f['q']['tri']), datei=f'Modelle/Kreaturen/{n}.glb', kb=round(os.path.getsize(p) / 1024), min=k['kasten'][0], max=k['kasten'][1], kreatur=True, einfaerbbar=False))
    aus.sort(key=lambda m: 0 if m.get('kreatur') else 1) if D.get('kreaturen_zuerst', True) else None
    json.dump(dict(paket=stage.TITEL, fuer=D['fuer'], einheiten='Meter, Y oben, Vorderseite +Z; Ursprung und Maße wie beim jeweiligen alten Baustein', modelle=aus), open(f'{ST}/manifest.json', 'w'), ensure_ascii=False, indent=1)
    print(len(aus), 'Modelle,', sum(bool(m['clips']) for m in aus), 'animiert,', nf(sum(m['dreiecke']['einzeln'] for m in aus)), 'Dreiecke, ohne Beschreibung:', [m['name'] for m in aus if not m['beschreibung']])


def raster(n): sp = 12 if n <= 144 else 16; return sp, -(-n // sp)


def kacheln():
    from PIL import Image, ImageDraw, ImageFont
    M = json.load(open(f'{ST}/manifest.json'))['modelle']; gross = len(M) <= 24; w, h = (480, 384) if gross else (240, 192); items = []
    for m in M:
        n = m['name'].split('_', 1)[1] if not m.get('kreatur') else m['name']; o = dict(url=f"/b/kreaturen/{n}.glb" if m.get('kreatur') else f"/b/stufen/{PFX}_{n}_pc.glb", dir=D.get('kachelblick', [.6, .32, 1]), bg=D['kachelfarbe'], boden=D['kachelboden'], zoom=1.12); lo, hi = m['min'], m['max']; g = [b - a for a, b in zip(lo, hi)]; diag = sum(q * q for q in g) ** .5
        if g[1] > .8 * diag: o['zoom'] = .92   # hohe Dinge ganz zeigen
        if -lo[1] > .25 * g[1] or lo[1] > .4 * diag: o['floor'] = False   # hängt oder schwebt
        if not m.get('kreatur') and not os.path.exists(f'{BAU}/stufen/{PFX}_{n}_pc.glb'): o['url'] = '/m/' + m['datei']
        if m['clips'] and m.get('kreatur'): o.update(clip='Idle', t=0.3)
        o.update(D.get('ansicht', {}).get(n, {})); items.append(o)
    k = -(-len(items) // 2); P = []; sp0 = 10
    for i in range(2):
        j = f'{S}/tools/.k{PFX}{i}.json'; json.dump(items[i * k:(i + 1) * k], open(j, 'w')); P.append(subprocess.Popen([f'{S}/tools/schwer.sh', 'bild', 'node', 'tools/wiese.cjs', j, f'{BAU}/kacheln{i}.png', str(sp0), str(w), str(h)], cwd=S, env={**os.environ, 'LAB': '0', 'M': ST, 'B': BAU}, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True))
    for p in P: a = p.communicate()[0]; print(a.strip().splitlines()[-1][:200]); assert p.returncode == 0, a[-600:]
    B = [Image.open(f'{BAU}/kacheln{i}.png').convert('RGB') for i in range(2)]; T = []
    for q in range(len(items)): b, r = B[q // k], q % k; T.append(b.crop(((r % sp0) * w, r // sp0 * h, (r % sp0 + 1) * w, (r // sp0 + 1) * h)))
    sp, ze = raster(len(T)); I = Image.new('RGB', (sp * 160, ze * 128), D['kachelfarbe_css'])
    for q, t in enumerate(T): I.paste(t.resize((160, 128), Image.LANCZOS), (q % sp * 160, q // sp * 128))
    os.makedirs(f'{ST}/Bilder', exist_ok=True); I.save(f'{ST}/Bilder/kacheln.jpg', quality=84); f1 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30); f2 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 22 if gross else 14); G = list(dict.fromkeys(m['gruppe'] for m in M)); sp = max(3, min(5, max(sum(m['gruppe'] == g for m in M) for g in G))) if gross else 10; H = 16 + sum(56 + -(-sum(m['gruppe'] == g for m in M) // sp) * (h + 30) for g in G); K = Image.new('RGB', (sp * w + 32, H), D['farben']['bg']); Z = ImageDraw.Draw(K); y = 12
    for g in G:
        Z.text((18, y + 6), g, D['farben']['ink'], font=f1); y += 52; L = [(m, T[i]) for i, m in enumerate(M) if m['gruppe'] == g]
        for i, (m, t) in enumerate(L):
            x = 16 + i % sp * w; yy = y + i // sp * (h + 30); K.paste(t.crop((2, 0, w - 2, h)), (x + 2, yy)); s = m['titel']
            while Z.textlength(s, font=f2) > w - 10: s = s[:-2].rstrip() + '…' if not s.endswith('…') else s[:-2].rstrip() + '…'
            Z.text((x + 4, yy + h + 4), s, D['farben']['ink'], font=f2)
        y += -(-len(L) // sp) * (h + 30) + 4
    K = K if gross else K.resize((K.width * 3 // 4, K.height * 3 // 4), Image.LANCZOS); K.save(f'{ST}/Katalog.jpg', quality=86, optimize=True); print('Kacheln', I.size, 'Katalog', K.size, os.path.getsize(f'{ST}/Katalog.jpg') // 1024, 'KB')


def seite():
    M = json.load(open(f'{ST}/manifest.json'))['modelle']; s = open(f'{HIER}/galerie.html').read(); sp, ze = raster(len(M)); tri = sum(m['dreiecke']['einzeln'] for m in M) / 1e6
    daten = dict(vorsatz=PFX, raeume=D['raeume'], sicht=[[r[0], r[1], r[3], r[5]] for r in D['sicht']], start=D['start'], boden=D['boden'], clips=D['clips'], farbstart=D.get('farbstart', {}), gruppenlos=D.get('gruppenlos', {}), blick=D.get('blick'), kurz=bool(D.get('bewegung')))
    F = D.get('filme', []); film = '' if not F else '<section class="band"><h2>' + D.get('filmtitel', 'Aus dem laufenden Kampf') + '</h2><div class="filme">' + ''.join(f'<figure><video src="Bilder/{k}.mp4" poster="Bilder/{k}.jpg" controls muted loop playsinline preload="none"></video><figcaption><b>{t}</b>{b}</figcaption></figure>' for k, t, b in F) + '</div></section>\n'
    E = {'@FILMEOBEN@': film if D.get('filme_zuerst') else '', '@FILME@': '' if D.get('filme_zuerst') else film, '@TITEL@': stage.TITEL, '@MEHR@': open(f'{ST}/Quelle/ansicht.js').read() if os.path.exists(f'{ST}/Quelle/ansicht.js') else '', '@SUCHE@': D['suche'], '@FARBEN@': ';'.join(f'--{k}:{v}' for k, v in D['farben'].items()), '@UNTER@': D['unter'], '@SUCHBEISPIEL@': D['suchbeispiel'], '@SP@': str(sp), '@ZE@': str(ze), '@TEXT@': D['text'], '@DATEN@': json.dumps(daten, ensure_ascii=False).replace('</', '<\\/'),
         '@ZAHLEN@': f'<div><b>{len(M)}</b>Modelle</div>{D.get("zahlen") or f'<div><b>{sum(bool(m["clips"]) for m in M)}</b>animiert</div>'}<div><b>{tri:.1f}'.replace('.', ',') + ' Mio.</b>Dreiecke</div>'}
    for a, b in E.items(): s = s.replace(a, b)
    open(f'{ST}/{D["datei"]}.html', 'w').write(s); print('Seite', len(s) // 1024, 'KB')


def readme():
    M = json.load(open(f'{ST}/manifest.json'))['modelle']; G = list(dict.fromkeys(m['gruppe'] for m in M)); o = []
    for g in G:
        o += [f'### {g}', '', '| Modell | Datei | Bewegung | Dreiecke voll | PC | Quest |', '| --- | --- | --- | --- | --- | --- |']
        for m in M:
            if m['gruppe'] == g: c = ', '.join(m['clips']) if m.get('kreatur') else (m['bewegung'] or ('bewegte Teile' if m['clips'] else '–')); o.append(f"| {m['titel']} | `{m['name']}` | {c} | {nf(m['dreiecke']['einzeln'])} | {nf(m['dreiecke']['pc'])} | {nf(m['dreiecke']['quest'])} |")
        o.append('')
    b = ['| Ansicht | vorher | Aufrufe | PC neu | Aufrufe | Quest neu | Aufrufe |', '| --- | --- | --- | --- | --- | --- | --- |'] + ['| ' + ' | '.join([r[0]] + [nf(x) for x in r[1:]]) + ' |' for r in D['sicht']]
    p = ['| vorher | nachher |', '| --- | --- |'] + [f'| ![{t} vorher](Bilder/{k}_vorher.jpg) | ![{t} nachher](Bilder/{k}_nachher.jpg) |' for k, t in D['raeume'].items()]; s = open(f'{ST}/Quelle/README.vorlage.md').read()
    for a, q in {'@LISTE@': '\n'.join(o), '@SICHT@': '\n'.join(b), '@BILDER@': '\n'.join(p), '@ANZAHL@': str(len(M)), '@ANIMIERT@': str(sum(bool(m['clips']) for m in M)), '@MIO@': f"{sum(m['dreiecke']['einzeln'] for m in M) / 1e6:.1f}".replace('.', ',')}.items(): s = s.replace(a, q)
    open(f'{ST}/README.md', 'w').write(s); print('README', len(s) // 1024, 'KB')


if __name__ == '__main__':
    for f in sys.argv[2:] or ('manifest', 'kacheln', 'seite', 'readme'): globals()[f]()

import json,sys,glob,os
sys.path.insert(0,'/tmp/claude-0/s/770833075347/scratchpad/bau4'); from altinfo import info
R='/tmp/claude-0/s/770833075347/scratchpad/rw_4/v2/assets/'; Z=json.load(open('/tmp/claude-0/s/770833075347/scratchpad/bau4/zaehl.json')); z={}
for d in Z.values():
    for k,v in d['z'].items(): z.setdefault(k,[]).append(v)
A=info(R+'sonnengrab.glb'); 
for f in sorted(glob.glob(R+'sonnenfeuer/*.glb')): A.update(info(f))
o=['# Bestand der Ebene 4 (Die versunkene Wüste)','','Gezählt im laufenden Spiel (`tools/stage.cjs` mit `ZAEHL`, Startwerte 1, 7, 23, 42), Maße und Dreiecke aus den Dateien des Spiels. Maße: kleinste und größte Ecke in Metern.','',f'## Bausteine ({len(A)})','','| Alter Name | je Ebene | Dreiecke | von | bis | bewegte Teile |','|---|---|---|---|---|---|']
for n,d in A.items():
    v=z.get(n,[]); s='-' if not v else str(v[0]) if min(v)==max(v) and len(v)==4 else f'{min(v)}–{max(v)}'+('' if len(v)==4 else ' (nicht in jeder Spielart)')
    o.append(f"| {n} | {s} | {d['tri']} | {' '.join(f'{x:.2f}' for x in d['lo'])} | {' '.join(f'{x:.2f}' for x in d['hi'])} | {', '.join(sorted(set(t[1] for t in d['teile'])))} |")
o+=['','Aus dem gemeinsamen Vorrat steht zusätzlich `Pebble_Round_2` (30 Kiesel). `GK_`-Bausteine setzt die Ebene keine: `GK_Becken` und Fackeln werden in level4.js nur geladen, die Karte (layout4.js) und die Welt (world4.js) benutzen sie nicht (Zählung oben und Suche im Quelltext).','']
open(os.environ['M']+'/Quelle/BESTAND.md','w').write('\n'.join(o))

import subprocess, json, re, os
S='/tmp/claude-0/s/770833075347/scratchpad'; A=S+'/rw_2/v2/assets/'; Z=json.load(open(S+'/bau2/z2.json')); mx={}
for d in Z.values():
    for k,v in d['z'].items(): mx[k]=max(mx.get(k,0),v)
def lauf(*f): return subprocess.run(['python3',S+'/bau2/skripte/bestand.py',*f],capture_output=True,text=True).stdout.splitlines()
def zeilen(L):
    R=[]
    for l in L:
        m=re.match(r'(\S+)\s+(\d+) x(\[.*?\]) y(\[.*?\]) z(\[.*?\]) (\S*)',l)
        if m: R.append((m[1],int(m[2]),m[3],m[4],m[5],m[6],sorted(set(re.findall(r'"bew":"(\w+)"',l)))))
    return R
V=zeilen(lauf(A+'raureif.glb')); Mo={r[0]:r[1] for r in zeilen(lauf(A+'raureif_mobil.glb'))}; N=[]
for f in sorted(os.listdir(A+'nordlicht')): N+=[(f[:-4],*r[1:]) for r in zeilen(lauf(A+'nordlicht/'+f))][:1]
C=[(n,lauf(A+f'creatures/{n}.glb')) for n in 'FrostWolf FrostKnight SnowWraith FrostLantern IceScorpion FrostGiant FrostColossus PolarFox'.split()]
o=['# Bestand Stage 2 – Das Frostschloss (vor dem Umbau)','','Gemessen aus den Dateien im Spiel. **max** = größte Zahl je Ebene über die Seeds 1 bis 12 (Zählung aller StaticBatch- und Scatter-Aufrufe, 0 = in diesen Seeds nicht aufgestellt oder als bewegtes Einzelmodell geladen). Maße in Metern, Vorderseite +z.','','## Bausteine aus `raureif.glb` / `raureif_mobil.glb` (RF_*)','','| Name | max | Dreiecke PC | Quest | x | y | z |','| --- | ---: | ---: | ---: | --- | --- | --- |']
o+=[f'| {r[0][3:]} | {mx.get(r[0],0)} | {r[1]} | {Mo.get(r[0],"–")} | {r[2]} | {r[3]} | {r[4]} |' for r in V]
o+=['','## Zusatzmodelle `assets/nordlicht/` (NZ_*)','','| Name | max | Dreiecke | x | y | z |','| --- | ---: | ---: | --- | --- | --- |']+[f'| {r[0][3:]} | {mx.get(r[0],0)} | {r[1]} | {r[2]} | {r[3]} | {r[4]} |' for r in N]
o+=['','Clips: Eissperre „Open“ 2,2 s (zwölf Eisdornen ziehen sich zurück) · Minentor „Break“ 1,5 s (fünf Bohlen brechen) · Grubenlampe „Idle“ 8 s.','','## Kreaturen','','| Name | Dreiecke | Höhe | Clips (Sekunden) |','| --- | ---: | --- | --- |']
for n,L in C:
    cl=re.search(r'Clips (\[.*\])',L[0]); r=zeilen(L); t=sum(x[1] for x in r); o.append(f"| {n} | {t} | {r[0][3] if r else ''} | {', '.join(f'{a} {b}' for a,b in eval(cl[1]))} |")
o+=['','Trefferzeitpunkte (aus `level2.js`, müssen bleiben): Wolf Sprung 0,45 · Eisgeist 0,5 (Clip Cast) · Frostlaterne 0,75 (Schuss aus 1,75 m) · Frostritter 0,6 (Attack, Attack, Sweep; Block beim Treffer) · Eisskorpion Spucken 0,6 (aus 1,5 m), Pinch 0,45 · Frostriese Attack 0,75, Stomp 1,0, Throw 0,95 (Fels in 4,3 m), Roar 0,9 · Hrimgar Attack 0,7, Leap 0,8 + 0,8 Flug, Volley 0,8, Cast 0,9 bis 1,0, Breath 1,05 (dann 1,7 s), Slam 0,9, Roar 1,3.','',
'## Angriffseffekte (RuneFX unter `assets/spells/`)','','wolfsbiss, frostgeheul, eisklinge, geisterhauch, frostfunke, eisstachel, riesenstampf, eisbrocken, kolosshieb, eisdornen, kristallsalve, frostatem, eissturm, zapfenregen, bannkreis, phasensturm, sprungschlag. Dauerschleifen: geisterhauch/area, frostatem/area, eissturm/area, zapfenregen/area + flight, bannkreis/area.','',
'## Im Code aus einfachen Körpern gebaut (`world2.js`, `ice2.js`, `mood2.js`)','','- Boden: gemalte Leinwand 2048 plus Schnee-Shader ohne Relief','- Bergring (Ringfläche 140 bis 330 m) und 26 Kegel am Horizont','- See: Fläche mit Shader, wenn NZ_See fehlt ganz im Code','- Spalte: Tiefenfläche bei −9,6 m','- Siegel: Ringfläche und Lichtsäule (Zylinder)','- Torsperre: Fläche in Torform und drei Runen aus Ringen','- Mine: dunkler Kasten 4,2 × 3,4 × 3,2 m, Kruste als Fläche, Ersatzbretter','- Wolken aus Ikosaedern (nur Frosttag), Polarlicht-Shader, Schneefall, Lichtpunkte','- Warnkeil des Frostatems (`f3wedge`, Kreisausschnitt)','- Notfassungen (Quader, Kegel), falls ein Kit fehlt; bleiben als Rückfall','',
'## Geteilte Modelle, die die Ebene zeigt','','Beute (Trank, Trank_Korken, Zauberrolle, Münze, Goldschlüssel), Truhe (`RF_Truhe`), Hirsch (Ebene 1).','','## Messung altes Spiel (Seed 7, PC, 1280 × 800): Dreiecke / Zeichenaufrufe','','start 532 Tsd./76 · tor 361/28 · hof 274/21 · siegel 623/88 · spalte 431/42 · see 541/59 · hoehle 203/41 · tunnel 272/41 · ruine 114/23 · mine 506/45 · poi1 587/71 · poi2 112/24 · wald 64/14 · boden 353/55. Keine Konsolenfehler.']
open('/home/user/Risk-of-Bonk/stages/2-reifkrone/Quelle/BESTAND.md','w').write('\n'.join(o)+'\n'); print(len(V),len(N)); print('\n'.join(o[-60:-28]))

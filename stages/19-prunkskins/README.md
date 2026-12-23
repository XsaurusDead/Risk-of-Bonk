# Prunk-Skins: 50 neue Skins für die zehn Magier

Jeder kaufbare Skin ist jetzt eine eigene Figur statt einer neuen Farbe: eigenes Gewand, eigener Kopfschmuck, eigener Stab, Flügel, Schweife oder Begleiter, eigene Bewegungen und ein eigener Auftritt. Die zehn kostenlosen Grundlooks bleiben, wie sie sind.

![Alle 50 Skins](Bilder.jpg)

Film mit allen 50 Skins (Auftritt, Pose, Zauber): `Bilder/film.mp4`

## Das ist neu

- **50 eigene Figuren** mit je 61.000 bis 65.000 Dreiecken (Quest: 15.000 bis 19.000) und 38 bis 88 Knochen. Flügel schlagen, Drachen winden sich, Schweife, Bänder und Umhänge schwingen nach.
- **Zehn Bewegungen je Skin:** Stehen, Gehen, Zaubern, Winken, Jubeln, Reden, Nicken, Fallen, dazu neu **Auftritt** und **Pose**.
- **Auftritt:** Beim Anprobieren, Anlegen und Dazukommen erscheint die Figur in einer Lichtsäule mit Druckwelle.
- **Aura:** leuchtender Bodenkreis, Teilchen, die um die Figur schweben, Laufspur und ein Stoß aus dem Stab bei jedem Zauber, passend zum Skin.
- **Stoff:** Randlicht, pulsierende Glut und ein wandernder Glanz. Manche Skins schillern.
- **Skin-Laden und Spiegel:** Bildkarten für alle 60 Skins, mit Name, Stufe (Selten bis Göttlich) und Preis. Die Puppe führt den gewählten Skin mit Auftritt, Pose und Zauber vor und dreht sich.
- **Eigene Sicht:** Bodenkreis und Laufspur siehst du auch selbst, gedämpft. Abschalten unter Einstellungen → Effekte → **Skin-Aura**.
- **Sieg:** Die Mitspieler jubeln.

![Skin-Laden](Bilder/laden.jpg)

![Drei Mitspieler im Frostschloss, Quest-Fassung](Bilder/koop_frostschloss.jpg)

## Einbauen

Der Patch setzt auf `main` bei `af81cfa` auf.

1. Im Spielordner `git apply Einbau/einbau.diff`.
2. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren (neuer Ordner `magier/prunk/`, 102 MB, 103 Dateien).
3. Vor dem Hochladen `node tools/fassung.mjs` ausführen. `vorrat.js` ändert sich nicht, das ist nachgerechnet.
4. Empfohlen: die 100 abgelösten Farbbilder aus `Einbau/abgeloest.txt` löschen (41 MB). Das Spiel lädt sie nur noch, wenn ein Prunk-Skin fehlt. Ohne sie springt das ältere Modell aus `assets/mages/` ein, das ist geprüft. Die Bilder der zehn Grundlooks und `magier/<Figur>.glb` bleiben nötig.

Zu beachten:

- **Spielstände, Preise und Schlüssel bleiben gleich.** Wer einen Skin schon gekauft hat, bekommt die neue Figur.
- **Mehrspieler:** keine neuen Nachrichten und keine neuen Felder. Aussehen, Zauberzähler und Gang stehen schon in der Haltung, daraus entstehen alle Effekte bei jedem Mitspieler selbst.
- **Neuer Skin:** Eintrag in `prunkdaten.js` (kommt aus `Quelle/prunkdaten.py`), Modell `magier/prunk/<Figur>_<Skin>.glb` und `_mobil.glb`, danach die Bildkarten mit `Quelle/bildkarten.cjs` neu backen.
- **Reihenfolge der Bildkarten** ist die von `SKINS` in `progress.js`, fünf je Zeile.
- **Modelle nicht mit gltf-transform bearbeiten.** Blick, Stab und Effekte suchen Knochen über ihre Namen.

## Dateien

- `v2/js/prunk.js` (neu): Stoff, Bodenkreis, Teilchen, Laufspur, Stoß und Auftritt. Zwei zusätzliche Zeichenaufrufe je Figur.
- `v2/js/prunkdaten.js` (neu, erzeugt): Titel, Text, Farben und Effekte jedes Skins.
- `v2/js/mages.js`, `hub.js`, `hubui.js`, `main.js`, `progress.js`, `settings.js`: Anschluss daran.
- `v2/assets/magier/prunk/`: 50 Skins in je zwei Fassungen, `Teile.webp`, `Kreise.webp` und `Karten.webp`. Geladen wird nur der Skin, der zu sehen ist (PC 1,3 bis 1,7 MB, Quest 0,5 bis 0,8 MB).
- `Quelle/`: baut Figuren, Bewegungen, Effektbilder, Bildkarten und den Film.

## Gemessen und geprüft

Dieselbe Ansicht mit drei Prunk-Mitspielern im Blick und mit ausgeblendeten Mitspielern:

| Ansicht | ohne Mitspieler | mit drei Prunk-Mitspielern | davon Effekte |
| --- | --- | --- | --- |
| Mine, PC | 566.000 Dreiecke, 82 Aufrufe | 776.000 Dreiecke, 98 Aufrufe | 6.000 Dreiecke, 6 Aufrufe |
| Wüste, Quest-Fassung | 324.000 Dreiecke, 98 Aufrufe | 377.000 Dreiecke, 113 Aufrufe | 4.000 Dreiecke, 6 Aufrufe |

- Alle 100 Modelle ohne Fehler im glTF-Prüfer.
- Mit nachgestellten Mitspielern ohne Fehler: Schloss und Ebenen 1 bis 5, dazu Umfallen, Wiederbeleben, Skinwechsel im Lauf und Jubeln.
- Im Laden und am Spiegel: anprobieren, kaufen, anlegen, zu wenig Münzen.
- Zweimal alle 60 Skins durchgeblättert: Der Speicher bleibt gleich. Beim ersten Erscheinen entsteht kein neuer Shader.
- Patch und Dateien auf eine frische Kopie von `main` gespielt und dort gestartet.
- **Nicht geprüft:** auf einer echten Brille und mit echten Mitspielern über das Netz.

## Alle Skins

| Magier | Skin | Stufe | Preis | Schwebt um die Figur | Laufspur | Schlüssel |
| --- | --- | --- | --- | --- | --- | --- |
| Aldren | **Drachenbändiger** | Selten | 300 | Flammen | Flammen | `aldren:Granat` |
| Aldren | **Jadekaiser** | Episch | 500 | Blätter | Blätter | `aldren:Jade` |
| Aldren | **Geodenweiser** | Mythisch | 800 | Kristallsplitter | Kristalle | `aldren:Amethyst` |
| Aldren | **Zeitenwächter** | Legendär | 1.200 | Zahnräder | Zifferblätter | `aldren:Bernstein` |
| Aldren | **Sternengott** | Göttlich | 2.000 | Sterne | Sterne | `aldren:Perlmutt` |
| Brann | **Tiefsee-Ingenieur** | Selten | 300 | Blasen | Blasen | `brann:Smaragd` |
| Brann | **Sturmhammer** | Episch | 500 | Blitze | Blitze | `brann:Saphir` |
| Brann | **Schmelzmeister** | Mythisch | 800 | Funken | Lava | `brann:Glut` |
| Brann | **Runenpanzer** | Legendär | 1.200 | Runen | Runen | `brann:Onyx` |
| Brann | **Götterschmied** | Göttlich | 2.000 | Goldfunken | Sterne | `brann:Perlmutt` |
| Corvin | **Pestdoktor** | Selten | 300 | Giftdampf | Giftdampf | `corvin:Smaragd` |
| Corvin | **Blutgraf** | Episch | 500 | Fledermäuse | Schatten | `corvin:Granat` |
| Corvin | **Eulenorakel** | Mythisch | 800 | weiße Federn | weiße Federn | `corvin:Perlmutt` |
| Corvin | **Phönixfeder** | Legendär | 1.200 | Glutfedern | Flammen | `corvin:Bernstein` |
| Corvin | **Rabenkönig** | Göttlich | 2.000 | Rabenfedern | Rabenfedern | `corvin:Saphir` |
| Kael | **Vulkanherz** | Selten | 300 | Funken | Lava | `kael:Obsidian` |
| Kael | **Geisterfeuer** | Episch | 500 | Seelen | Seelen | `kael:Eisblau` |
| Kael | **Nagafürst** | Mythisch | 800 | Giftdampf | Giftdampf | `kael:Jade` |
| Kael | **Abgrundfürst** | Legendär | 1.200 | Schatten | Schatten | `kael:Amethyst` |
| Kael | **Drachenkaiser** | Göttlich | 2.000 | Goldfunken | Flammen | `kael:Elfenbein` |
| Naia | **Korallenkönigin** | Selten | 300 | Blasen | Wasserringe | `naia:Granat` |
| Naia | **Perlenprinzessin** | Episch | 500 | Perlen | Wasserringe | `naia:Elfenbein` |
| Naia | **Quallenkaiserin** | Mythisch | 800 | Blasen | Seelen | `naia:Pflaume` |
| Naia | **Leviathan** | Legendär | 1.200 | Blasen | Wasserringe | `naia:Saphir` |
| Naia | **Koi-Göttin** | Göttlich | 2.000 | Kirschblüten | Wasserringe | `naia:Sakura` |
| Niva | **Schneeflockenprinzessin** | Selten | 300 | Schneeflocken | Schneeflocken | `niva:Saphir` |
| Niva | **Schneehase** | Episch | 500 | Herzen | Pfoten | `niva:Sakura` |
| Niva | **Winterrose** | Mythisch | 800 | Rosenblätter | Rosenblätter | `niva:Granat` |
| Niva | **Spinnenkönigin** | Legendär | 1.200 | Schatten | Spinnweben | `niva:Onyx` |
| Niva | **Nordlicht-Walküre** | Göttlich | 2.000 | Schneeflocken | Nordlicht | `niva:Smaragd` |
| Orin | **Anubis** | Selten | 300 | Schatten | Schatten | `orin:Onyx` |
| Orin | **Sonnenfalke** | Episch | 500 | Funken | Flammen | `orin:Glut` |
| Orin | **Mondpharao** | Mythisch | 800 | Sterne | Sterne | `orin:Eisblau` |
| Orin | **Skarabäuskönig** | Legendär | 1.200 | Giftdampf | Giftdampf | `orin:Jade` |
| Orin | **Ewiger Pharao** | Göttlich | 2.000 | Goldfunken | Sterne | `orin:Pflaume` |
| Sylva | **Kirschblütenfee** | Selten | 300 | Kirschblüten | Kirschblüten | `sylva:Sakura` |
| Sylva | **Herbstfürstin** | Episch | 500 | Ahornlaub | Ahornlaub | `sylva:Bernstein` |
| Sylva | **Winterhirschin** | Mythisch | 800 | Schneeflocken | Schneeflocken | `sylva:Eisblau` |
| Sylva | **Pilzhexe** | Legendär | 1.200 | Sporen | Sporen | `sylva:Pflaume` |
| Sylva | **Waldbrand** | Göttlich | 2.000 | Funken | Lava | `sylva:Obsidian` |
| Tiko | **Piratenkapitän** | Selten | 300 | Münzen | Wasserringe | `tiko:Saphir` |
| Tiko | **Glückskobold** | Episch | 500 | Kleeblätter | Regenbogen | `tiko:Jade` |
| Tiko | **Schreinfuchs** | Mythisch | 800 | Kirschblüten | Kirschblüten | `tiko:Sakura` |
| Tiko | **Wüstenprinz** | Legendär | 1.200 | Goldfunken | Sand | `tiko:Elfenbein` |
| Tiko | **Neunschwänziger Feuerfuchs** | Göttlich | 2.000 | Flammen | Flammen | `tiko:Obsidian` |
| Vesper | **Zuckerhexe** | Selten | 300 | Bonbons | Bonbons | `vesper:Sakura` |
| Vesper | **Kesselhexe** | Episch | 500 | Giftdampf | Giftdampf | `vesper:Smaragd` |
| Vesper | **Kürbishexe** | Mythisch | 800 | Fledermäuse | Flammen | `vesper:Glut` |
| Vesper | **Mondgöttin** | Legendär | 1.200 | Sterne | Sterne | `vesper:Perlmutt` |
| Vesper | **Sonnenfinsternis** | Göttlich | 2.000 | Schatten | Schatten | `vesper:Obsidian` |

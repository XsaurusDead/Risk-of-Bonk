# Notiz · Stand der Zauberbilder

**Fertig:** zehn Bilder in drei Fassungen (voll, PC, Quest) samt schlichter Fernfassung, Einbau in `hub.js` und `main.js`, Modul `zauberbilder.js`.

## Aufbau

- `kern.py`: Tonkörper (Marching Cubes), Flächen, Bewegungslisten, Vereinfachung, Ausgabe. `setze('voll'|'pc'|'q')` stellt die Fassung ein, `je(voll, pc, q)` wählt Werte je Fassung.
- `rahmen.py`: Rahmen, Eckstücke, Plakette, Kristall. `dinge.py`: Himmel, Wolken, Bäume, Schafe, Rauch, Funken.
- `szene_*.py`: die Motive. `bauen.py`: Bau und Kits. `verzeichnis.py` und `fertig.py`: Zahlen und Bilder für `doku.py`.
- `probe.py`: schneller Vorabtest aller Szenen ohne vollen Bau. `vorschau.py`: Bilder ohne Browser, einfach beleuchtet.
- Geformte Körper liegen im Zwischenspeicher `$BAU/ton/`, ein zweiter Bau ist darum viel schneller.

## Entscheidungen

- Ein Bild ist ein Netz und ein Zeichenaufruf. Der Shader schneidet die Welt an der Öffnung ab und drückt ihre Tiefe in den schmalen Raum zwischen Bild und Wand. Darum braucht es weder Maske noch zweiten Durchlauf.
- Bewegung liegt als Liste je Teil in der Datei. `stellung()` rechnet sie in `kern.py` und `zauberbilder.js` gleich; wer eine Seite ändert, muss die andere mitziehen.
- Einzeldateien: `kasten()` drückt die Welt perspektivisch zusammen und beschneidet sie am Rahmen, weil dort kein Shader abschneidet.
- Quest: Das Schnitzwerk des Rahmens ist Relief im Shader, Gräser und Bücher sind eigene, schlichte Formen statt vereinfachter feiner Netze.

## Offen

- Auf einer echten Brille nicht getestet, weder Bildrate noch Tiefeneindruck.

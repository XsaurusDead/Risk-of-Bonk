# Reel-Werkstatt für Spelldrawn

Alles, womit die Reels gebaut werden: Kamerafahrten im Spiel, eigene Musik, Schnitt, Texte je Plattform, Prüfung.

## Aufbau
- `studio/studio.cjs` startet das Spiel ohne Fenster und wartet auf Drehaufträge (`r.sh` schickt sie hin).
- `n51/buehne.sh`, `kette.sh`, `q*.txt`: Welten nacheinander starten und Szenen abdrehen. `w1neu.js` bis `w5neu.js`, `hub_neu.js`, `baum.js` beschreiben die Szenen, `buehne.js`, `welten.js`, `flug.js`, `ichsicht.js` sind die Helfer.
- `n51/musik/` und `genres.py`: selbst komponierte Musik und Klänge.
- `n51/reels/sNN.py`: ein Reel je Datei, `schnitt.py` und `reel.py` schneiden, `plattform.py` macht daraus drei Fassungen (Instagram, TikTok, YouTube).
- `n51/texte.py`: Titel, Texte, Hashtags. `plan.py`: Tage und Uhrzeiten. `geplant.txt`: was schon eingeplant ist.
- `n51/pruef.py`: prüft Länge, Lautstärke, Lichtblitze und Bildfehler.

## Neu aufsetzen
1. Ordner nach `/tmp/reelwerkstatt` kopieren (dort zeigen alle Pfade hin).
2. `SPIEL` auf den Ordner mit dem Spiel setzen, `SPIELNAME` auf den Namen der Speicherplätze im Browser.
3. In `studio/npm` die Pakete `three@0.180.0` und `peerjs@1.5.5` mit `npm pack` holen und in Ordner mit gleichem Namen entpacken.
4. Python-Umgebung in `tr/v`: numpy, scipy, numba, pillow, opencv-python-headless, fonttools.
5. `n51/kette.sh` starten (Dreh), dann `n51/bau.py` (Schnitt). `n51/bau.txt` enthält die Reihenfolge.

Ein Reel wird auf keiner Plattform zweimal gepostet. Kein Veröffentlichungsdatum nennen, nur „coming soon“.

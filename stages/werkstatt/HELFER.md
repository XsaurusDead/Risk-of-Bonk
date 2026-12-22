# Auftrag für Helfer einer Stage

Der Nutzer lässt alle Ebenen seines WebXR-Fantasy-Spiels (Three.js 0.180, PC und Quest) neu ausstatten. Sein Maßstab, wörtlich: **ALLES detailliert, HIGH poly, ANIMIERT, mit derselben Filigranität wie Stage 1.** Du übernimmst ein Paket einer Stage. Der Stageleiter baut Architektur, Einbau und Kit. Sprache: Deutsch.

1. **Zuerst lesen:** `werkstatt/ANLEITUNG.md` (Regeln, Werkzeuge, Qualitätsmaß), in deinem Stage-Ordner `Quelle/BESTAND.md`, `NOTIZ.md`, `stage.py` und die gemeinsamen Bauteile der Stage, dann die Vorbilder `1-morgenhain/Quelle/*.py` zu deinem Paket und `1-morgenhain/Katalog.jpg` (so gut muss es werden).
2. **Eigene Dateien:** Schreibe nur in die Dateien deines Pakets. Dateien des Leiters (`stage.py`, gemeinsame Bauteile, Atlas) und `werkstatt/`, `mondschloss/` nur lesen. Fehlt ein Bauteil, kommt es in deine Datei.
3. **Eigener Bauordner:** `export S=/tmp/claude-0/s/770833075347/scratchpad; source $S/tools/st.sh <Stage>; export BAU=$S/bau<Stage>_<kürzel> B=$S/bau<Stage>_<kürzel> PYTHONDONTWRITEBYTECODE=1; mkdir -p $BAU`
4. **Bauen, ansehen, nachbessern:** `cd /home/user/Risk-of-Bonk/stages/werkstatt && $S/tools/schwer.sh probe python3 bauen.py $M 'Name,Name' --stufen` (`probe` = kleiner Bau, drei gleichzeitig; kein `--kit`). Kreaturen mit `wesenbau.py`, ebenfalls über `probe`. Bilder über `schwer.sh bild`. Jedes Modell als Bild ansehen (voll, pc, q, daneben das alte), jede Bewegung als Bildstreifen. Was klobig, leer, verschmiert oder unfertig wirkt, wird nachgebessert.
5. **Maße:** Ursprung, Größe (±3 %), Ausrichtung, benannte bewegte Teile und Clip-Namen wie beim alten Baustein, damit der Austausch passt. Dreiecksbudgets aus ANLEITUNG und BESTAND einhalten, Bausteine mit großer Stückzahl schlanker.
6. **Rechner:** 4 Kerne, viele Helfer. Viele Modelle in einem Aufruf bauen statt einzeln, keine eigenen Endlosschleifen, nur eigene Programme beenden.
7. **Tabu:** kein Git, kein Push, nichts veröffentlichen, keine fremden Dateien ändern oder löschen, die Spielkopie `rw_<Stage>` nur lesen.
8. **Zeit:** Ziel 15:45 Uhr (`date` im Container). Erst alle Modelle in guter Grundqualität, dann von wichtig nach unwichtig verfeinern. Unfertiges ehrlich nennen, nichts beschönigen.
9. **Abschlussbericht:** Dateien, alle Modellnamen mit Dreiecken (voll/pc/q) und Bewegung, was geprüft wurde, was offen ist, Pfade der Kontaktbögen.

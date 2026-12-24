# Frosttal auf der Quest: feinere Modelle, Eishöhle neu

![Vorher und neu](Bilder.jpg)

## Das ist neu

**Eishöhle (Quest und PC):** Die Wände im Tunnel waren glatte, scharfkantige Flächen. Jetzt sind es einzelne Eisblöcke mit abgerundeten, hell leuchtenden Kanten. Quest und PC nutzen dieselbe Form.

**23 weitere Bausteine der Ebene 2 sind auf der Quest aus der Nähe feiner:**

- **Wächterstatue:** Schuppenpanzer, Schulterstücke mit Edelsteinen, Umhang mit Goldsaum, mehr Eisfedern am Helm.
- **Höhleneingang, Eisklippe, Gletscherfels, Eisfels, Eisbrocken:** abgerundete Kanten mit hellem Rand, Risse und Einschlüsse im Eis.
- **Eisnadeln und Kristalle:** helle Kanten, mehr Steine am Fuß.
- **Brunnen und Eisgrab:** rundere Becken, mehr Eiszapfen, der eingefrorene Ritter hat ein erkennbares Gesicht.
- **Kandelaber, Zauberbuch, Eisspiegel, Grabstein, Runenstein, Trank:** mehr Verzierung.
- **Frostfarn, Eisblume, Frostbeeren, kleiner Fels, Steinmann, Schneehaufen:** dichter oder runder.

Namen, Animationen und Platzierung sind gleich geblieben.

## Einbauen

Der Patch setzt auf `main` bei `da22dec` auf.

1. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren (6 Dateien, alle ersetzen gleichnamige).
2. Im Spielordner `git apply Einbau/einbau.diff`: nur ein Abschnitt in `docs/ASSETS.md`. Code ändert sich nicht.
3. **Rückseiten neu rechnen** für `reifkrone`, `reifkrone_mobil` und `reifkrone_mobil_plus`. Bis dahin bleiben die getauschten Bausteine einseitig.
4. **Hindernis der Eisklippe:** `RF_Eisklippe` hat auf der Quest jetzt denselben Grundriss wie am PC (Abweichung 0 cm, vorher 32 bis 43 cm). Die Form aus `UMRISS_PC` gehört deshalb nach `UMRISS`, und der PC-Eintrag kann weg.
5. Vor dem Hochladen `node tools/fassung.mjs` ausführen. Neue Dateinamen gibt es nicht, `v2/js/vorrat.js` bleibt.

Bausatz und `_fern.bin` gehören immer zusammen.

## Grundriss

Verglichen mit den PC-Modellen, zwischen Knie und Kopf. Tunnel und Höhleneingang stimmen jetzt überein (vorher bis 20 und 13 cm daneben). Beim Eisgrab reicht das PC-Modell an einzelnen Stellen bis 14 cm weiter hinaus (vorher 4 cm), bei der Eisblume 9 cm, bei den Frostbeeren sind es bis 8 cm. Alle anderen liegen bei höchstens 4 cm. Der Trank ist zu niedrig für den Vergleich.

## Gemessen und geprüft

256 Blicke in Ebene 2 (Dreiecke / Zeichenaufrufe), mit den alten Rückseiten-Listen. Keine Fehler, keine fehlenden Dateien.

| Fassung | vorher, teuerster Blick | neu, teuerster Blick | vorher, 90 % der Blicke unter | neu, 90 % unter |
|---|---|---|---|---|
| Quest | 436k / 162 | 438k / 164 | 291k | 298k |
| PC | 1.154k / 186 | 1.154k / 186 | 833k | 833k |

Der Abstand zur Quest-Grenze von 450k ist klein. Mit neuen Rückseiten kommen Dreiecke dazu, bitte danach noch einmal messen. Auf einer echten Quest wurde nichts getestet.

## So entstanden

Quelle: `2-reifkrone/Quelle/` (`misch=` bei Brunnen, Eisgrab, Eisspiegel, Schneehaufen, Trank und Frostbeeren; `grob=` beim Tunnel). Die übrigen sind mit `PFX=RK FARBE=0.05 node tools/assets/kit_schonend.mjs` aus den PC-Bausätzen verkleinert, danach `glb_pack.mjs`, `kit_dazu.mjs` und `einzelstufen.mjs`:

- aus `reifkrone.glb`: `Gletscherfels:1500:0.04:0.05:0.2 Eisfels:1100:0.02:0.05:0.2 FelsKlein:900:0.012:0.05:0.2 Eisbrocken:900:0.012:0.05:0.2 Kandelaber:2200:0.006:0.05:0.2 Zauberbuch:1700:0.005:0.05:0.2 Steinmann:1400:0.01:0.05:0.2`
- aus `reifkrone_plus.glb`: `Statue:3000:0.02:0.05:0.2 Eisblume:700:0.008:0.03:0.1 Eisnadel:1700:0.015:0.05:0.2 Eisnadeln:1900:0.015:0.05:0.2 KristallMittel:1300:0.008:0.05:0.2 Frostfarn:1000:0.02:0.03:0.1 Eisklippe:5000:0.05:0.05:0.2 Grabstein:2600:0.008:0.05:0.2 Hoehle:8000:0.05:0.05:0.2 Runenstein:3000:0.01:0.05:0.2`
- Tunnel, aus der PC-Fassung des Baukastens (54.526 Dreiecke): PC `Tunnel:30000:0.02:0.05:0.2`, Quest `Tunnel:12000:0.05:0.02:0.1`

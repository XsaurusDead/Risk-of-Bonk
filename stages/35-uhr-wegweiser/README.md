# Mine: Wanduhr mit Uhrwerk, Laterne am Wegweiser repariert

![Vorher und neu](Bilder.jpg)

## Das ist neu (Ebene 3)

- **Wanduhr (PC und Quest):** drei durchbrochene Zahnräder, Minutenstriche und Gewichte an echten Ketten. Auf der Quest gab es vorher nur ein Zahnrad, vier Stundenstriche und keine Gewichte. Pendel, Zeiger, Räder und Gewichte bewegen sich.
- **Wegweiser (Quest):** Die kleine Laterne hatte keine Streben, ihr Dach schwebte über der Flamme. Die Quest nimmt jetzt die PC-Fassung.

Maße und Aufhängung sind gleich geblieben, Hitboxen sind nicht betroffen.

## Einbauen

Nach den Paketen 33 und 34 einbauen. Die Dateien enthalten deren Stand, wer 35 einspielt, hat also auch die Gleise aus 34.

1. Den Inhalt von `v2/assets/` nach `v2/assets/` kopieren (4 Dateien, alle ersetzen gleichnamige). Code ändert sich nicht.
2. **Rückseiten:** `EH_Uhr` ist in beiden Zusatzbausätzen neu dazugekommen, in `erzherz_mobil_plus` hat sich `EH_Wegweiser` geändert.
3. Vor dem Hochladen `node tools/fassung.mjs` ausführen. Neue Dateinamen gibt es nicht.

Bausatz und `_fern.bin` gehören immer zusammen.

## Gemessen und geprüft

| Baustein | Dreiecke vorher | neu |
|---|---|---|
| Wanduhr, Quest | 658 | 5.227 |
| Wanduhr, PC | 1.393 | 5.227 |
| Wegweiser, Quest | 2.361 | 5.884 |

In der Ebene hängen vier Uhren und stehen drei Wegweiser (Karte `seed=7`).

256 Blicke in Ebene 3 (Dreiecke / Zeichenaufrufe), vorher heißt mit Paket 34. Keine Fehler, keine fehlenden Dateien.

| Fassung | vorher, teuerster Blick | neu, teuerster Blick | vorher, 90 % der Blicke unter | neu, 90 % unter |
|---|---|---|---|---|
| Quest | 388k / 100 | 388k / 100 | 289k | 290k |
| PC | 1.276k / 99 | 1.278k / 99 | 902k | 902k |

Im Spiel auf Quest- und PC-Fassung angesehen. Auf einer echten Quest wurde nichts getestet.

## So entstanden

Aus den vollen Modellen in `3-erzherz/Modelle/` mit `tools/assets/voll_kit.mjs`, verkleinert mit `PFX=EH FARBE=0.05 node tools/assets/kit_schonend.mjs`: `Uhr:3000:0.003:0.05:0.2`. Der Wegweiser ist unverändert aus `erzherz_plus` übernommen (`tools/assets/kit_dazu.mjs`).

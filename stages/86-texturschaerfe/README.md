# Paket 86: scharfe Texturen in 13 Bausätzen (Fehler beim Packen behoben)

Beim Packen teilen sich alle Ecken eines Netzes eine gemeinsame Schrittweite für die Bildkoordinaten. Lag ein Stück weit weg vom Nullpunkt (bis u = 1100), wurden daraus Schritte von bis zu **32 Bildpunkten**. Das Ergebnis waren schiefe Fugen, verschmierte Dreiecke und Streifen, am stärksten in den sechs neuen Pyramiden, am Pylon und an der großen Pyramide. Jetzt beträgt der Schritt überall höchstens einen viertel Bildpunkt (aus den fertigen Dateien ausgelesen).

![Links bisher, rechts neu: oben PC (Pylon), unten Brille (Ziegelpyramide)](Bilder.jpg)

## Einbauen

Nach Paket 85 (geht auch davor) im Ordner des Spiels:

```
node <dieser Ordner>/Einbau/uvsetzen.mjs .
```

Danach wie immer packen. Das Skript schreibt diese 13 Dateien in `v2/assets/` roh neu: `duenenglanz`, `reifkrone`, `stage1_neu` bis `stage4_neu` (je PC und `_mobil`) und `erzherz`. Es kommt keine neue Datei dazu.

- Es tauscht nur Datenströme mit Bildkoordinaten aus und erkennt jeden am Fingerabdruck des alten. Was du inzwischen geändert hast, bleibt unberührt.
- Erwartete Ausgabe: 13 Zeilen mit `ok`. `--pruefen` am Ende zeigt sie, ohne etwas zu schreiben.
- Form, Ecken, Dreiecke und ihre Reihenfolge bleiben gleich, deshalb gelten alle Fern- und Rückseitenlisten weiter.

## Kosten

Keine Dreiecke, keine Zeichenaufrufe, kein Bildspeicher. Die Bausätze werden zusammen 0,9 MB größer (roh).

## Geprüft

- Auf main `2b38c21`: 163 von 163 Netzen ausgetauscht. 1,13 Millionen Ecken mit den Originalen verglichen, 224 davon (Große Pyramide, kleine Pyramide, Wandrelief) fanden keinen Treffer und behalten ihren alten, um ganze Bildbreiten verschobenen Wert.
- Pyramiden innen und außen auf Brille und PC alt gegen neu verglichen, Rundblicke am Start der Ebenen 1 bis 3 auf Brille und PC: keine Fehlermeldung, nichts verrutscht.
- **Nicht geprüft:** eine echte Quest, der VR-Turbo und die geänderten Bauteile der Ebenen 1 bis 3 aus der Nähe.

## Für später

`Quelle/uvgenau.mjs` hat die genauen Werte aus den ungepackten Originalen geholt. Damit der Fehler nicht wiederkommt, laufen neue Bausätze bei mir vor dem Packen durch `stages/85-ankunftstor/Quelle/u_nah.mjs`.

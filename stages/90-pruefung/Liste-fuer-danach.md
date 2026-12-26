# Liste für danach: Schönheitsfehler

Nichts hiervon stürzt ab oder blockiert das Spiel. Die Punkte unter „Früher gesehen“ stammen aus den Nahprüfungen der letzten Tage und sind auf 74a5839 nicht einzeln neu geprüft. Einige können inzwischen behoben sein.

## Fertige Vorschläge

| Ort | Fehler | Datei |
|---|---|---|
| Ebene 1, Brille und PC | Kleiner schwarzer Fetzen auf der Flanke der Moosfelsen `Rock_Medium_2` und `Rock_Medium_4`, rund 70 Felsen je Karte. `moosrand()` holt dort Moosreste an die Oberfläche, die ganz im Stein steckten. | `Vorschlag/moosfels.patch` |
| Ebene 1, Herbstabend | Die drei Kronen im Wichteldorf bleiben grün, der Wald ringsum ist bunt. Sie stehen im unbewegten Netz, das die Herbstfarbe nicht kennt. | `Vorschlag/herbstkronen.patch` |
| Alle Fassungen | Jede besuchte Ebene bleibt bis zum Ende der Sitzung im Arbeitsspeicher. | `Vorschlag/speicher.patch` |

![Moosfels: links jetzt, rechts mit Vorschlag](Moosfels.jpg)

Der Moosfels-Vorschlag ist in VR-Turbo und am PC gelaufen und angesehen.

![Herbstkronen: links jetzt, rechts mit Vorschlag](Herbstkronen.jpg)

Der Herbstkronen-Vorschlag ist in VR-Turbo und am PC (Herbst) und in der Brillen-Fassung (Sommer, dort unverändert grün) gelaufen und angesehen. Er kostet rund einen Zeichenaufruf mehr.

### Zum Speicher-Vorschlag

Der Zuwachs besteht fast ganz aus den Netzen der Bausätze. Der Vorschlag legt sie beim Betreten einer Ebene für alle anderen Ebenen in je einen Blob und holt sie zurück, bevor die Ebene wieder gebaut wird. Neu ist `auslagern.js`, dazu kommen vier Zeilen in `main.js` und eine in `bosswerk.js`.

| Nach allen fünf Ebenen, wieder im Schloss | heute | mit Vorschlag |
|---|---|---|
| Brille, gleiche Reihenfolge, gleiche Karte | 643 MB | 433 MB |

Geprüft mit einer Falle, die jeden Zugriff auf ein ausgelagertes Netz mit Aufrufstelle meldet:
- Brille und VR-Turbo: alle fünf Ebenen mit Schloss dazwischen und Rückkehr in eine schon besuchte Ebene. PC: Ebenen 1, 3, 1 und 1, 2, 1. Dort liegen von Ebene 1 allein 155 MB draußen
- Brille: direkter Übergang von Ebene zu Ebene ohne Schloss. Dort spart der Vorschlag etwas weniger (461 MB nach allen fünf), weil die alte Welt beim Auslagern noch steht
- Bosse aller Ebenen in der Brillen-Fassung, nachdem vorher andere Ebenen besucht waren: Eichbart (19), Hrimgar (17), Morl (18), Kheret (19), Azgoroth (23) und Phönix (27), jeweils alle Angriffe
- Ebene 1 frisch gegen Ebene 1 nach dem Zurückholen, je vier Blicke: gleiche Welt

- Zu zweit in der Brillen-Fassung (Gastgeber und Mitspieler im selben Prüfbrowser, mit nachgebildeter Leitung statt PeerJS): Ebenen 1 und 2 mehrmals, mit und ohne Schloss dazwischen, beide im selben Kartenstand
- Zahlenfelder der Bausätze vor dem Auslagern und nach dem Zurückholen verglichen (große Felder in Stichproben): Ebene 1 alle 16.567 gleich, Ebene 2 alle 14.498 gleich

Kein Zugriff ins Leere, keine Fehlermeldung, keine fehlende Datei.

Der Lauf zu zweit hat eine Schwäche gezeigt, die im Patch behoben ist: Zurückgeholte Netze lagen in einem gemeinsamen Puffer. Beim nächsten direkten Übergang blieb die ganze Ebene geladen, solange ein einziges Netz noch in der Szene stand. Mit der behobenen Fassung wiederholt: Rundreise über alle fünf Ebenen in der Brille (wieder 433 MB), Ebenen 1, 2, 1 in VR-Turbo und am PC, der Lauf zu zweit und der Vergleich der Zahlenfelder. Aus der Fassung davor stammen die Bosskämpfe, der Bildvergleich, die Rundreise über alle Ebenen in VR-Turbo und der direkte Übergang durch alle fünf Ebenen.

**Vor dem Einspielen wissen:**
- Der Blob liegt außerhalb der Seite. Chromium kann ihn auf die Platte legen, wenn der Speicher knapp wird. Ob der Browser der Quest das tut und wie schnell er ihn zurückliest, ist nicht gemessen. Im Prüfbrowser dauerte das Zurückholen von 57 MB 76 ms.
- Boss-Effekte benutzen auch Modelle fremder Ebenen, etwa der Frostkoloss das Lagerfeuer der Wiese. Diese Modelle bleiben geladen (`bossmodelle()` in `bosswerk.js`). Wer künftig in einer Ebene Bausteine einer anderen einsetzt, muss sie dort oder in `VORSATZ` eintragen, sonst bleiben sie unsichtbar.
- `auslagern.js` muss in den Vorrat und in die Fassungen, wie jede neue Datei.
- Die Shaderprogramme bleiben weiter liegen (183 am Anfang, rund 720 nach allen Ebenen), weil ihre Stoffe im Bausatz weiterleben.

## Früher gesehen

**Schloss**
- Sessel- und Sofabezüge aus der Ferne fleckig, Geländerstäbe der Halle zum Teil braun, Theke mit gezacktem Goldornament
- Säulenkopf der Halle mit gezacktem Loch, dunkles Dreieck am Regalsockel neben der Harfe
- Zimmer: Bettdecke zackig, am PC eine Lücke am Nachttisch
- Kleinteile aus der Ferne mit Lücken oder kantig: `WI_Baeumchen`, `WI_Baumstern`, `SM_Korb_T`, `SM_Kissen_T`, `SM_Kordel`, `SM_Puppe`, `SB_Fensterkissen_T`, `SD_Eisblume`, `SD_Druse`, `SD_Wolle`, `SD_Drachenei_T`
- Schatzkammer und Anhänger: Teile mit niedriger Bildauflösung

**Ebene 1**
- `MH_Blumenwagen` und `MH_Bush_Common_Flowers` kantig, Tür des Haintors grob, dunkler Spalt an Hausecken
- Fellteppich der Jagdhütte, `WS_Pilzhaus` aus der Ferne
- Zwei Blicke liegen knapp über 600.000 Dreiecken

**Ebene 2**
- Der Startblick durch das Tor ist auf der Brille mit rund 640.000 Dreiecken der schwerste der Ebene (Karte 5, vor und nach `9b69109` ähnlich)
- Trittsteine kantig und streifig, Hügel am Schneemann kantig, Druckwelle des Heulens kantig
- Truhe aus der Ferne schwarz gestreift (noch zu prüfen)

**Ebene 3**
- Türkises Teil hinter dem Portal, Helligkeitsstufe an einer Mauernaht, Riss im Umhang des Zwergenwächters, Fledermausohr

**Ebene 4**
- Rand des Treibsands eckig, Rücken der Widdersphinx kantig, Kobra-Statuen in der Arena
- `B4_Wasserturm` und `B4_Palast` aus der Ferne dunkel fleckig, Miniaturen auf der Karte

**Ebene 5**
- `GT_Gelaender` und `GT_Kette` aus der Ferne mit Lücken, `GT_Turm` in der ersten Fernstufe verschmiert, Flammen in den Mäulern der Drachenwächter

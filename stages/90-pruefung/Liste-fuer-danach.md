# Liste für danach: Schönheitsfehler

Nichts hiervon stürzt ab oder blockiert das Spiel. Die Punkte unter „Früher gesehen“ stammen aus den Nahprüfungen der letzten Tage und sind auf 74a5839 nicht einzeln neu geprüft. Einige können inzwischen behoben sein.

## Fertige Vorschläge

| Ort | Fehler | Datei |
|---|---|---|
| Ebene 1, Brille und PC | Kleiner schwarzer Fetzen auf der Flanke der Moosfelsen `Rock_Medium_2` und `Rock_Medium_4`, rund 70 Felsen je Karte. `moosrand()` holt dort Moosreste an die Oberfläche, die ganz im Stein steckten. | `Vorschlag/moosfels.patch` |
| Ebene 1, Herbstabend | Die drei Kronen im Wichteldorf bleiben grün, der Wald ringsum ist bunt. Sie stehen im unbewegten Netz, das die Herbstfarbe nicht kennt. | `Vorschlag/herbstkronen.patch` |

![Moosfels: links jetzt, rechts mit Vorschlag](Moosfels.jpg)

Der Moosfels-Vorschlag ist in VR-Turbo und am PC gelaufen und angesehen.

![Herbstkronen: links jetzt, rechts mit Vorschlag](Herbstkronen.jpg)

Der Herbstkronen-Vorschlag ist in VR-Turbo (Herbst) und in der Brillen-Fassung (Sommer, dort unverändert grün) gelaufen und angesehen, am PC noch nicht. Er kostet rund einen Zeichenaufruf mehr.

## Neu gesehen, ohne Vorschlag

- Arbeitsspeicher: Jede besuchte Ebene bleibt geladen (nach allen fünf rund 640 MB). Nicht mehr gebrauchte Ebenen freizugeben wäre der wichtigste nächste Schritt für lange Sitzungen auf der Brille. Nachgemessen: Der Zuwachs besteht fast ganz aus den Netzen der Bausätze. Ebene 4 bringt 52 MB `DG_`, 23 MB Bausteine ohne Vorsatz und 11 MB Fernlisten mit. Die Bilder werden beim Verlassen schon heute aus dem Grafikspeicher entfernt. Die Shaderprogramme bleiben dagegen liegen, weil ihre Stoffe im Bausatz weiterleben: 183 am Anfang, 719 nach allen fünf Ebenen.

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
- Trittsteine kantig und streifig, Hügel am Schneemann kantig, Druckwelle des Heulens kantig
- Truhe aus der Ferne schwarz gestreift (noch zu prüfen)

**Ebene 3**
- Türkises Teil hinter dem Portal, Helligkeitsstufe an einer Mauernaht, Riss im Umhang des Zwergenwächters, Fledermausohr

**Ebene 4**
- Rand des Treibsands eckig, Rücken der Widdersphinx kantig, Kobra-Statuen in der Arena
- `B4_Wasserturm` und `B4_Palast` aus der Ferne dunkel fleckig, Miniaturen auf der Karte

**Ebene 5**
- `GT_Gelaender` und `GT_Kette` aus der Ferne mit Lücken, `GT_Turm` in der ersten Fernstufe verschmiert, Flammen in den Mäulern der Drachenwächter

# Paket 77: bedrohliche Gangteile für Ebene 5 (Auftrag 6) und deine sieben Kammern fertig eingerichtet

![Deine Kammern mit den neuen Teilen (PC)](Gaenge.jpg)

22 neue Bausteine im eigenen Bausatz `stage5_neu` (alle mit `GT_` davor), alle mit eigener Fernfassung. Fast alles bewegt sich: Ketten schwingen, Lava fließt, die Orgel spielt, Augen folgen, Seelen kreisen in ihren Käfigen, der Wasserspeier hebt die Schwingen.

Dazu ein **fertiger Vorschlag für deine neuen Gänge** (`Einbau/gaenge.diff`), mit Kollision und Licht, im Spiel geprüft: Man läuft durch einen Drachenschädel in das Gerippe, Dämonen hocken in der Glut, ein Fallgittertor öffnet die Ahnenhalle.

## Einbauen

1. `Einbau/v2/` kopieren (neue Dateien, Meshopt, noch ohne RWZ1).
2. `Einbau/code.diff` anwenden (passt auf main `7a5853a`): eine Zeile in `glutthron.js` lädt den Bausatz.
3. `Einbau/gaenge.diff` anwenden (passt auf main `7a5853a`): ändert `gang5.js` und eine Zeile in `gangbau5.js` (Liste `GROSS`). Das sind deine Dateien, nimm davon, was dir gefällt. Ohne dieses Diff sieht man im Spiel nichts Neues.

Neue Dateien für Vorrat und Fassung:

- `v2/assets/stage5_neu.glb`, `v2/assets/stage5_neu_fern.bin` (PC, 7,3 MB, gepackt rund 5,1 MB)
- `v2/assets/stage5_neu_mobil.glb`, `v2/assets/stage5_neu_mobil_fern.bin` (Brille, 3,1 MB, gepackt rund 2,1 MB)

Die beiden `_fern.bin` sind absichtlich leer (8 Byte): Die Fernfassungen stecken schon im Modell.

**Rückfall:** Kommt der Bausatz nicht an, läuft die Ebene weiter (mit gesperrter Datei geprüft). Mit `gaenge.diff` fehlen dann die neuen Teile, ihre Kollision bleibt stehen.

## Was `gaenge.diff` in den Kammern ändert

| Kammer | Neu | Dafür weg |
|---|---|---|
| Startraum | zwei `Titan` (1,2) stemmen links und rechts die Decke, `Schaedelportal` als Ausgang, zwei `Lavaspeier` hinter den Feuerbecken | zwei Galgen, zwei Schilde, zwei Drusen, zwei Fackeln, zwei kleine Gruppen; vier Fackeln etwas versetzt |
| Drachengerippe | vier `Rippenbogen` im Abstand von 4 m, darüber `Rueckgrat`, schwingende Glutlaternen | beide alten `Rippen`; Fackeln und Gruppen stehen zwischen den Bögen |
| Glutstrom | zwei `Speier` (1,65) auf Pfeilern in der Lava, gegenüber den großen Fällen | zwei Säulenbündel, zwei versetzt |
| Kettenbrücke | zwei `Kettenanker` an den Wänden, zwei große `Seelenkaefig` | nichts, zwei Felsaugen versetzt |
| Wende vor der Ahnenhalle | `Feuerauge` an der Ostwand, `Klauenbecken`, `Runenobelisk` | Becken, Banner, eine Gruppe |
| Ahnenhalle | `Fallgittertor` als Eingang, an beiden Wänden je sechs Felder abwechselnd `Hoellenwand` und `Lavafenster`, zwei `Seelenkaefig` | beide DammTore, Banner, sechs Fackeln, zwei Käfige, zwei Felsaugen. Deine zehn Statuen stehen jetzt vor den Pfeilern der Wandfelder |
| Seelenkammer | sieben `Seelenkaefig` in drei Höhen | die sieben kleinen Käfige |
| Dornengang | drei `Dornenbogen` zwischen deinen Ranken, `Gebeinhaufen` am Knochenbaum | eine Gruppe, ein Käfig |
| Kettengang | zwei Paare `Kettenpfeiler`, dazwischen `Kettenvorhang`, ein `Seelenkaefig` | einzelne Ketten und Käfige, eine Fackel, eine Gruppe |
| Hof der Höllenglocke | zwei `Hoellenwaechter` (0,72) vor dem Schwarzen Tor, ein `Seelenkaefig` | zwei Statuen, ein Käfig |

Im Diff stehen zwei kleine Helfer: `neu(name, x, z, rot, s, kreise, mehr)` setzt ein Teil samt Kollision in Maßen des Bausteins, `seele(x, z, s, hoch)` hängt einen Seelenkäfig mit grünem Licht auf.

Noch nicht verbaut und frei: `Hoellenorgel` (6,6 m breit, 8,9 m hoch, z. B. für die große Halle), `Lavarinne` (Bodenrinne mit begehbarem Gitter), `Klauenfackel` (Wandfackel).

## Kollision

Vorn ist immer +z, alle Maße in Metern vom Ursprung des Bausteins bei Maßstab 1. Für die verbauten Teile steht die Kollision schon in `gaenge.diff`.

| Baustein | Vorschlag |
|---|---|
| `Hoellenorgel` | Kasten x −3,5 bis 3,5, z −1,4 bis 0,9; davor die Bank x −1,3 bis 1,3 bis z 1,8 |
| `Lavarinne` | keine; Gitter liegt 0,28 m über dem Boden. Eine Laufhöhe dafür gibt es im Spiel noch nicht |
| `Klauenfackel` | keine, bei etwa 1,6 m Höhe an die Wand hängen; Flamme 1,3 m vor der Wand |

## Geprüft

| Lauf | Ergebnis | Dreiecke im Blick |
|---|---|---|
| PC, alle 22 Bausteine einzeln in Ebene 5 | keine Fehler, keine 404 | |
| PC, alle Kammern mit `gaenge.diff` | keine Fehler, keine 404 | 374k bis 886k, Torhof 1165k |
| Brille, alle Bausteine einzeln | keine Fehler, keine 404 | |
| Brille, alle Kammern mit `gaenge.diff` | keine Fehler, keine 404 | 100k bis 262k; Torhof 439k (ohne das Diff 429k, dort zählt die große Halle dahinter mit); Startplatz 262k (ohne 225k) |
| VR-Turbo, Startraum und Ahnenhalle | keine Fehler, keine 404 | |
| Brille, `stage5_neu_mobil.glb` gesperrt | Ebene läuft, nur Warnungen | |
| Wege vom Startplatz bis zum Hals, Halbmesser 0,42, 0,75 und 1,0 m | alle Kammern, Truhen und Lager erreichbar | |

Nicht geprüft: Fliegen durch die Kammern (der Besen kann durch Torbögen und Schädel hindurchfliegen, ihre Oberteile haben keine Kollision), Koop, Kampfverhalten der Gegner zwischen den neuen Teilen. Auf einer echten Quest wurde nichts getestet.

## Abgelöst

Nichts. Es kann keine Datei gelöscht werden.

## Alle Bausteine

![Alle neuen Teile einzeln (PC)](Bilder.jpg)

| Baustein | Was | Grundfläche | Höhe | begehbar | Dreiecke PC / Brille |
|---|---|---|---|---|---|
| `Hoellenwand` | Höllenwand: Wandfeld aus Basaltquadern: Blendbogen mit gehörntem Riesenschädel über gekreuzten Speeren, Dornengesims, glühende Risse. Rückseite z = 0, 5,6 m breit, 9,6 m hoch, 1,2 m tief; reiht sich lückenlos. | 5.9 × 2.2 m | 9.6 m | nein | 15.6k / 3.3k |
| `Lavafenster` | Lavafenster: Wandfeld mit hohem Spitzbogenfenster: Dahinter fließt Lava herab, davor Maßwerk aus schwarzem Eisen, über die Fensterbank laufen Lavatropfen. Gleiche Maße wie die Höllenwand (5,6 × 9,6 m), leuchtet weit in den Gang. | 5.9 × 1.8 m | 9.6 m | nein | 14.4k / 2.7k |
| `Feuerauge` | Feuerauge: Riesiges Drachenauge in der Wand: geschuppte Lider in einem Ring aus Basaltkeilen, die Iris glüht, der Blick wandert langsam durch den Gang. Rückseite z = 0, 4,9 m Durchmesser, Mitte im Ursprung (bei 4 bis 7 m Höhe aufhängen). | 5.0 × 2.0 m | 4,9 m Durchmesser | nein | 9.6k / 2.6k |
| `Hoellenorgel` | Höllenorgel: Orgel aus Eisen, Gold und Basalt: Die Knochentasten spielen von allein, aus fünf Pfeifen schlagen Flammen, obenauf ein gekrönter Drachenkopf. 6,6 × 2,9 m, 8,9 m hoch, Rückseite z = −1,2. | 7.0 × 3.0 m | 9.3 m | nein | 29.8k / 7.2k |
| `Fallgittertor` | Fallgittertor: Torwand quer durch den Gang: Spitzbogen mit hochgezogenem Dornengitter, darüber ein Drachenschädel aus Eisen, daneben Zugketten und Feuerschalen. Durchgang 5,2 m breit und mindestens 5,6 m hoch, Wand 12 × 1,7 m, 10,2 m hoch. | 12.7 × 5.4 m | 10.9 m | ja | 30.1k / 7.4k |
| `Lavaspeier` | Lavaspeier: Drachenmaske an der Wand speit Lava in ein Becken; der Ablauf des Beckens passt an die Lavarinne. Rückseite z = 0, 3,8 m breit, 6,4 m hoch, Becken bis z = 2,3. | 4.1 × 3.1 m | 6.5 m | nein | 15.9k / 5.6k |
| `Lavarinne` | Lavarinne: Vier Meter Bodenrinne mit fließender Lava zwischen Basaltblöcken, darüber ein begehbares Eisengitter mit Goldnieten. 2,2 × 4 m (entlang z), Gitter 0,28 m über dem Boden; reiht sich lückenlos. | 2.2 × 4.0 m | 0.3 m | ja | 6.8k / 0.3k |
| `Hoellenwaechter` | Höllenwächter: Geflügelter Drachenwächter aus dunklem Stein mit goldenen Kanten auf einem Quadersockel mit Dornen und Glutsteinen; Augen und Rachen glühen. Grundfläche 4,4 × 3,6 m, Flügelspannweite 6,2 m, 8,2 m hoch. | 6.2 × 4.1 m | 8.2 m | nein | 22.4k / 7.1k |
| `Titan` | Gefesselter Titan: Ein versteinerter Titan steckt bis zur Hüfte im Basalt und stemmt die Decke. Lava glüht in seinen Rissen, schwingende Ketten hängen an den Handgelenken, die Augen pulsieren langsam. Wandteil: Rückseite z = −1, 6,4 m breit, 2,6 m tief, 9,9 m hoch. | 6.5 × 2.5 m | 10.0 m | nein | 36.3k / 10.5k |
| `Speier` | Wasserspeier: Geflügelter Dämon hockt sprungbereit auf einem Pfeiler und bläst Glut aus dem Maul; die Schwingen heben sich langsam. Pfeiler 1,8 m Grundfläche, Hocker bei 3,2 m, gesamt 6,3 m hoch, Spannweite 5,6 m. | 5.4 × 2.6 m | 6.8 m | nein | 17.5k / 6.5k |
| `Runenobelisk` | Runenobelisk: Gebrochener Obelisk aus Vulkanglas: Die Spitze schwebt über der Bruchstelle, Splitter kreisen, Runen glühen. Grundfläche 2,6 m, 7,6 m hoch. | 3.4 × 3.2 m | 7.4 m | nein | 4.8k / 2.1k |
| `Kettenpfeiler` | Kettenpfeiler: Pfeiler aus schwarzem Basalt, von armdicken Ketten umschlungen und von Eisenreifen gehalten; Drachenmasken blicken nach vorn und hinten, aus den Rissen glüht es. Grundfläche 2,4 m, 9,8 m hoch. | 2.8 × 4.2 m | 9.8 m | nein | 33.8k / 7.1k |
| `Kettenanker` | Kettenanker: Drachenmaske an der Wand mit einem Ring im Maul, von dem zwei schwere Ketten zur Decke gespannt sind; der Ring zittert. Wandteil: Rückseite z = 0, Schild 2,9 m breit, Ketten enden 9,6 m hoch und 3,2 m vor der Wand. | 3.6 × 3.3 m | 9.7 m | nein | 13.9k / 5.7k |
| `Kettenvorhang` | Kettenvorhang: Eisenbalken unter der Decke, daran elf Ketten mit Haken, Gewichten, Schädeln und Glutlaternen; jede schwingt für sich. 4,6 m breit, Balken auf 9,4 m, unterster Haken 2,9 m über dem Boden. | 5.7 × 1.0 m | 10.8 m | nein | 31.7k / 9.7k |
| `Seelenkaefig` | Seelenkäfig: Mannshoher Käfig mit Krone aus Dornen, darin kreist eine gefangene Seele aus grünem Licht. Aufhängung im Ursprung, 6,2 m lang (3 m Kette, 3,2 m Käfig), schwingt langsam. | 2.0 × 2.0 m | hängt, 6,2 m lang | nein | 3.6k / 1.8k |
| `Dornenbogen` | Dornenbogen: Spitzbogen aus zwei geschmiedeten Klingen, nach innen und außen mit Dornen besetzt, am Scheitel ein glühendes Auge. Für Gänge von 9,6 m Breite: lichte Weite 8,8 m, 9,5 m hoch. | 11.3 × 1.9 m | 9.8 m | ja | 9.3k / 4.2k |
| `Klauenfackel` | Klauenfackel: Eiserner Drachenarm aus der Wand, der eine lodernde Fackel hält. Wandteil: Rückseite z = 0, Flamme 1,3 m vor der Wand, 2,6 m hoch. | 0.9 × 1.8 m | 2.4 m | nein | 3.1k / 1.2k |
| `Klauenbecken` | Klauenbecken: Eine Drachenklaue bricht aus dem Boden und trägt eine Feuerschale. Grundfläche 2,4 m, Schale 2,6 m hoch, Flamme bis 4,6 m. | 2.6 × 2.6 m | 4.6 m | nein | 6.8k / 1.5k |
| `Rippenbogen` | Drachenrippen-Bogen: Zwei Rippen eines Riesendrachen spannen sich über den ganzen Gang, oben der Wirbel, unten Basaltsockel mit Eisenreif. Glühende Risse, Dornen, zwei schwingende Ketten mit Glutlaterne. Für Gänge von 11,2 m Breite. | 13.0 × 2.4 m | 10.9 m | ja | 16.0k / 5.4k |
| `Rueckgrat` | Rückgrat unter der Decke: Vier Riesenwirbel in einer Reihe entlang z, 4 m lang, auf der Höhe des Wirbels im Rippenbogen (Oberkante 10,9 m). Verbindet Bögen, die 4 m auseinander stehen. | 2.1 × 4.0 m | 10.7 m | nein | 11.7k / 3.5k |
| `Schaedelportal` | Schädelportal: Ein Drachenschädel als Tor: Man geht zwischen den Kiefern hindurch, die Reißzähne hängen über dem Kopf, in den Augenhöhlen brennt es. Durchgang 5,2 m breit, 5,2 m hoch; gesamt 11,2 × 6 m, 10,2 m hoch. | 11.7 × 7.3 m | 10.7 m | ja | 27.7k / 9.4k |
| `Gebeinhaufen` | Gebeinhaufen: Berg aus gehörnten Schädeln, Knochen und zerbrochenen Klingen, dazwischen glimmt es. 3,6 × 2,8 m, 2,3 m hoch. | 3.6 × 2.8 m | 2.6 m | nein | 25.2k / 5.2k |

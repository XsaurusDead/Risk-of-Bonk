# Prüfung von main 74a5839: Brille und VR-Turbo

Geprüft mit dem Prüfbrowser und Software-Grafik, nicht auf einer echten Quest. An main wurde nichts geändert.

**Ergebnis:** kein Absturz, keine Fehlermeldung, keine fehlende Datei. Zwei sichtbare Fehler, beide sind inzwischen auf main behoben (Glutfleck seit `df771dc`, Weltenbaum seit `e5c4156`). Kleinere Schönheitsfehler stehen in der [Liste für danach](Liste-fuer-danach.md).

## Zwei Befunde, beide behoben

### 1. Glutfleck im Endkampf (Ebene 5), auf main seit df771dc

**Der Glutfleck ist auf der Brille eine einfarbige Scheibe mit 20 Ecken.** Er bleibt nach jeder Lavaeruption rund vier Sekunden liegen. Überlagern sich mehrere, entsteht ein flacher gelber Kreis. Am PC steht dort ein bewegter Lavasee.

![Links bisher, rechts der Vorschlag: oben Azgoroths Feuerspur, unten der Ausbruch](Glutfleck.jpg)

`Vorschlag/glutfleck.patch` ändert nur `v2/js/azgoroth.js` (Funktion `scheibe` und eine Stelle in `loadAzgor`). Der Fleck zeigt dann erstarrte Kruste mit glühenden Rissen, pulst leicht und kühlt aus.

- Weiterhin ein Netz und ein Zeichenaufruf je Fleck. Dazu kommt ein einziges Bild mit 128 × 128 Punkten.
- Das Bild entsteht beim Laden der Ebene, nicht mitten im Kampf.
- Alle Flecken teilen sich ein Netz. Bisher blieb nach jedem Fleck eines im Speicher liegen.
- Schaden, Größe und Dauer sind unverändert, die PC-Fassung ebenso.
- Gelaufen in Brille und VR-Turbo mit Azgoroth, keine Fehler, keine fehlende Datei.

### 2. Weltenbaum (Ebene 1), auf main seit e5c4156

**Der Weltenbaum zerfällt auf der Brille ab etwa 70 m in lose, eckige Platten.** Er ist 2,5-mal so groß wie ein gewöhnlicher Baum, bekommt aber dieselben Entfernungsgrenzen. Er zeigt also schon die gröbste Fernform, wenn er noch so groß im Bild steht wie sonst ein Baum in 28 m Entfernung. Als Wahrzeichen ist er von weit her zu sehen, zum Beispiel gleich neben dem Startplatz.

![Links jetzt, rechts mit Vorschlag: oben vom Startplatz aus, unten herangezoomt](Weltenbaum.jpg)

`Vorschlag/weltenbaum.patch` ändert nur `v2/js/world1.js` (drei Stellen): Bäume über 1,8-facher Größe behalten auf der Brille auch in der Ferne ihr mittleres Modell.

- Kosten am Startplatz: zwei Zeichenaufrufe mehr (134 auf 136) und unter 1.000 Dreiecke (305.000 vorher wie nachher).
- Keine neue Datei, die PC-Fassung ist unverändert.
- Gelaufen in Brille (Sommer) und VR-Turbo (Herbst), keine Fehler, keine fehlende Datei.

## Ohne Befund

| Prüfung | Umfang |
|---|---|
| Gepackte Bilder gegen ungepackte | 468 verschiedene Bilder aus allen Ebenen und dem Schloss, jedes Bild Punkt für Punkt verglichen. Keines sichtbar schlechter, auch `GT_Boden_Relief` nicht |
| Lage der feinen Bilder | 197 Paare aus kleiner und feiner Fassung: nichts gedreht, nichts gespiegelt, keine Farbverschiebung |
| Bosse | alle Angriffe und Phasenwechsel von Eichbart, Hrimgar, Morl und Kheret, dazu Azgoroth und der Phönix, in Brille und VR-Turbo |
| Rundgang mit Bildern | Standardblicke in allen fünf Ebenen in Brille und VR-Turbo, dazu das Schloss: Halle, elf Räume und zwei Zimmer im Brillen-Modus, Halle und fünf Räume in VR-Turbo |
| PC-Fassung, Stand `e5c4156` | je vier Blicke in allen fünf Ebenen, dazu das Schloss mit Halle und elf Räumen |
| Live-Stand `9b69109` (Eishöhle in Ebene 2 entfernt, Wand vor dem Schlafzimmerspiegel weg) | 25 Karten der Ebene 2 gebaut (je 10 Orte), Ebene 2 mit Schloss in Brille und VR-Turbo ohne Fehlermeldung, vier Blicke in Ebene 2 und zwei Schlafzimmer angesehen. Die ausgelieferten `index.html` und `turbo.html` stimmen mit main überein |
| Mehrere Ebenen in einer Sitzung | Brille und VR-Turbo je alle fünf Ebenen mit Schloss dazwischen, kein Absturz |

## Hinweis zum Arbeitsspeicher

Wiederholte Besuche derselben Ebene kosten nichts Nennenswertes (dreimal Ebene 1: im Schloss jeweils rund 299 MB). Jede **neue** Ebene bleibt aber geladen. Nach allen fünf Ebenen in einer Sitzung waren es rund 640 MB und im Brillen-Modus rund 720 Shaderprogramme, am Anfang rund 250 MB und 183. Was eine echte Quest dabei macht, ist nicht gemessen. Für eine Vorführung über alle Ebenen ist es am sichersten, die Seite zwischendurch einmal neu zu laden.

Ein fertiger Vorschlag dazu liegt in `Vorschlag/speicher.patch` (nach allen fünf Ebenen 433 statt 643 MB), beschrieben in der [Liste für danach](Liste-fuer-danach.md).

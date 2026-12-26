# Prüfung von main 74a5839: Brille und VR-Turbo

Geprüft mit dem Prüfbrowser und Software-Grafik, nicht auf einer echten Quest. An main wurde nichts geändert.

## Ein Befund, mit fertigem Vorschlag

**Der Glutfleck im Endkampf ist auf der Brille eine einfarbige Scheibe mit 20 Ecken.** Er bleibt nach jeder Lavaeruption rund vier Sekunden liegen. Überlagern sich mehrere, entsteht ein flacher gelber Kreis. Am PC steht dort ein bewegter Lavasee.

![Links bisher, rechts der Vorschlag: oben Azgoroths Feuerspur, unten der Ausbruch](Glutfleck.jpg)

`Vorschlag/glutfleck.patch` ändert nur `v2/js/azgoroth.js` (Funktion `scheibe` und eine Stelle in `loadAzgor`). Der Fleck zeigt dann erstarrte Kruste mit glühenden Rissen, pulst leicht und kühlt aus.

- Weiterhin ein Netz und ein Zeichenaufruf je Fleck. Dazu kommt ein einziges Bild mit 128 × 128 Punkten.
- Das Bild entsteht beim Laden der Ebene, nicht mitten im Kampf.
- Alle Flecken teilen sich ein Netz. Bisher blieb nach jedem Fleck eines im Speicher liegen.
- Schaden, Größe und Dauer sind unverändert, die PC-Fassung ebenso.
- Gelaufen in Brille und VR-Turbo mit Azgoroth, keine Fehler, keine fehlende Datei.

Einspielen im Hauptordner des Spiels: `patch -p1 < glutfleck.patch`

## Ohne Befund

| Prüfung | Umfang |
|---|---|
| Gepackte Bilder gegen ungepackte | 468 verschiedene Bilder aus allen Ebenen und dem Schloss, jedes Bild Punkt für Punkt verglichen. Keines sichtbar schlechter, auch `GT_Boden_Relief` nicht |
| Lage der feinen Bilder | 197 Paare aus kleiner und feiner Fassung: nichts gedreht, nichts gespiegelt, keine Farbverschiebung |
| Bosse | alle Angriffe und Phasenwechsel von Eichbart, Hrimgar, Morl und Kheret, dazu Azgoroth und der Phönix, in Brille und VR-Turbo |
| Mehrere Ebenen in einer Sitzung | Brille und VR-Turbo je alle fünf Ebenen mit Schloss dazwischen, kein Absturz |

## Hinweis zum Arbeitsspeicher

Wiederholte Besuche derselben Ebene kosten nichts Nennenswertes (dreimal Ebene 1: im Schloss jeweils rund 299 MB). Jede **neue** Ebene bleibt aber geladen. Nach allen fünf Ebenen in einer Sitzung waren es rund 650 MB und im Brillen-Modus rund 720 Shaderprogramme, am Anfang 290 MB und 183. Was eine echte Quest dabei macht, ist nicht gemessen. Für eine Vorführung über alle Ebenen ist es am sichersten, die Seite zwischendurch einmal neu zu laden.

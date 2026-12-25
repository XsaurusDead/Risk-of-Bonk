# Paket 66: Gegenstände im Schloss regen sich wirklich

![Je Zeile ein Ablauf von links nach rechts: Kleiderschrank, Truhe, Kessel, Harfe, Grammophon, Teetasse, Drehbank, Standuhr, Alraunen, Aquarium, Regenwolke](Bilder.jpg)

Bisher gab es beim Anfassen der meisten Gegenstände nur Funken, einen Klang und einen Spruch. Jetzt bewegen sich die Gegenstände selbst.

## Das ist neu (`schlossregung.js`)

- **Kleiderschrank:** Beide Türen schwingen auf und federn nach. Dahinter hängen Umhänge an einer Messingstange, innen an den Türen ein Spiegel und Schals. Danach fallen die Türen wieder zu.
- **Truhe am Bett:** Der Deckel springt auf, Münzen fliegen heraus, prallen ab und bleiben kurz liegen. Wurde der Fund heute schon geholt, liegen nur Socken darin. Eine verschlossene Truhe rüttelt und das Schloss klappert.
- **Kessel:** Die Kelle rührt, der Sud schwappt, die Blasen wachsen, und er nimmt für einige Sekunden die Farbe des Gebräus an.
- **Harfe:** Jede Saite schwingt einzeln als leuchtende Spindel aus, die Noten springen.
- **Standuhr:** Die Zeiger zeigen die echte Uhrzeit des Geräts, das Pendel schwingt im Sekundentakt. Fragt man nach der Zeit, laufen die Zeiger einmal herum.
- **Grammophon:** Der Arm hebt sich, die Platte steigt auf, überschlägt sich und landet wieder. Danach wippt der Trichter im Takt.
- **Teetasse:** Schwebt heran, neigt sich zweimal und kehrt auf die Untertasse zurück.
- **Drehbank:** Werkstück und Schwungrad laufen an, ein Eisen fährt am Holz entlang, gedrehte Späne fliegen.
- **Nähmaschine:** Nadel, Handrad, Schwungrad, Tritt und Garnrolle laufen, der Stoff wandert. Die Tischkante sticht nicht mehr durch den Stoff.
- **Alraunen:** Eine springt schreiend aus dem Topf und zappelt, die anderen ducken sich. Beim Schlaflied wiegen sich alle drei.
- **Himmelsglobus:** Bekommt einen kräftigen Schwung, der ausläuft, mit Sternen ringsum.
- **Aquarium:** Die Fische flitzen zum Futter und kreisen unter der Oberfläche.
- **Pflanzen gießen:** Eine kleine Wolke ballt sich, regnet sich aus und hinterlässt einen Regenbogen.

Die Abläufe hängen an den vorhandenen Reaktionen in `schlossdinge.js`. Was dort `geteilt` ist, sehen auch Mitspieler. Texte, Klänge, Belohnungen und Abklingzeiten sind unverändert.

## Einbauen (gegen main `4724e2a`, nach Paket 65)

1. `Einbau/code.diff` anwenden: `schloss.js`, `schlossdinge.js`.
2. `Einbau/v2/js/` kopieren: `schlossregung.js` ist neu und muss in den Vorrat. `fallen.js` entspricht jetzt dem Stand von main `8d61368` (mit dem Speer-Auslöser für Mitspieler), einziger Unterschied: `schwarm` wird exportiert.
3. `vorrat.js` und die Fassung in `index.html` neu erzeugen.

Keine Modelle, keine Texturen. `schlossregung.js` braucht `bruch.js`, `tore.js` (Paket 64) sowie `ziele.js` und `fallen.js` (Paket 65).

## Technik

`schloss.js` legt die beweglichen Teile von zwölf Bausteinen (`REGT`) nicht mehr ins Sammelnetz, sondern merkt sich Baustein und Lage in `b.regt`. Jedes dieser Stücke ist ein eigenes Netz mit Raumlicht und Fernstufen. Die Ecken kennen ihr Glied, jedes Glied hat eine Matrix. Nichts wird in den Modellen geändert. Gerechnet wird nur in sichtbaren Räumen. Schrank und Truhe zeigen ihr Inneres als gerechnetes Bild auf wenigen Dreiecken, und nur solange sie offen sind.

## Geprüft

- Alle 13 Abläufe im Schloss auf Brille (`?leicht=1`) und PC, ohne Fehler und ohne fehlende Dateien. Socken und verschlossene Truhe nur auf der Brille.
- Nicht geprüft: VR-Turbo, echte Quest, zwei Spieler gleichzeitig.

# Paket 78: Bildpacker für die Brille (ASTC, auf der Grafikkarte gerechnet)

Auf der Brille belegen die Bilder jetzt weniger als ein Drittel des Grafikspeichers, ohne sichtbaren Unterschied. Keine Bilddatei wird geändert, kein neuer Download, nichts von fremden Servern.

| Brille, nach dem Betreten (Startplatz) | vorher | nachher |
|---|---|---|
| Ebene 1 | 389 MB | 116 MB |
| Ebene 2 | 438 MB | 128 MB |
| Ebene 3 | 372 MB | 118 MB |
| Ebene 4 | 364 MB | 115 MB |
| Ebene 5 (mit Paket 77) | 403 MB | 117 MB |

Das ist der Speicher aller Bilder, im Testbrowser Aufruf für Aufruf mitgezählt. Der gewonnene Platz ist die Grundlage für feinere Bilder auf der Brille, die ich als Nächstes schicke.

![Vergleich: links unverdichtet, Mitte gepackt, rechts Ausschnitt nebeneinander](Bilder.jpg)

## Einbauen

1. `Einbau/v2/js/packbild.js` kopieren (neue Datei, in Vorrat und Fassung aufnehmen).
2. `Einbau/main.diff` anwenden (passt auf main `4aba2b0`). Es sind drei Zeilen in `main.js`:
   - oben bei den Einbindungen: `import { macheBildpacker } from './packbild.js';`
   - nach `const lightKits = …`: `const packer = macheBildpacker(renderer, lightKits());` (muss vor dem ersten Laden von Bildern stehen)
   - in der Hauptschleife vor `try { update(dt); }`: `if (packer.offen) packer.bild(…);`

Ohne Schritt 2 passiert nichts.

## Wie es arbeitet

Jedes Bild wird wie bisher geladen und hochgeladen. Danach rechnet die Grafikkarte es in ASTC 4×4 um (ein Byte je Bildpunkt statt vier) und tauscht es aus. Hinter der Schwarzblende geschieht das in großen Schritten, im Spiel in kleinen Häppchen (12 000 Blöcke je Bild). In Ebene 2 waren beim Einblenden noch 41 Bilder offen und nach gut 200 gezeichneten Bildern noch 6. Bei 72 Bildern je Sekunde wäre die Schlange also nach etwa drei Sekunden leer; in dieser Zeit sieht man die unverdichteten Bilder.

- **Gepackt werden** Bilder ab 256×256 aus Dateien und Modellen sowie die großen gemalten Bodenkarten (über 4 Millionen Punkte).
- **Nicht gepackt werden** Anzeigetafeln und andere Leinwände, Bildstapel, Spiegel, Schatten und alles, was sich nach dem ersten Hochladen ändert. Wird ein gepacktes Bild ausgetauscht, stellt sich der Packer selbst zurück, und es bleibt unverdichtet.

## Rückfall

- Am PC und auf Karten ohne ASTC bleibt alles unverändert.
- Beim Start packt der Packer vier Probebilder, liest sie zurück und vergleicht. Stimmt etwas nicht, schaltet er sich ab und schreibt eine Warnung.
- `?astc=0` in der Adresse schaltet ihn ab. So lässt sich auf einer echten Brille direkt vergleichen.

## Geprüft

| Lauf | Ergebnis |
|---|---|
| Schloss und Ebenen 2 bis 5 (Brille), gleiche Blicke mit und ohne Packer, alle Bilder fertig gepackt | keine Fehler, keine 404. Der mittlere Unterschied (Median) liegt je Blick bei 1 bis 2,3 von 255 Helligkeitsstufen. Größere Unterschiede gibt es nur bei Bewegtem: Hand und Stab, Schnee, Funken, Portale, Feuer |
| Ebenen 1 bis 5 (Brille), Speichermessung mit und ohne Packer | keine Fehler, keine 404 |
| VR-Turbo, Ebene 1 | keine Fehler, keine 404 |
| Bild austauschen, austauschen mitten im Packen, löschen mitten im Packen, Leinwand dreimal neu malen, Normalenbild | Farben stimmen, keine Grafikfehler |

**Nicht geprüft:** eine echte Quest, der Betrieb innerhalb einer VR-Sitzung (hier gibt es nur den Browser mit Brillen-Einstellung), wie viel Zeit das Packen auf dem Chip der Brille wirklich kostet, Koop. Bitte beim ersten Start auf der Brille kurz hinsehen; bei Problemen hilft `?astc=0` sofort.

## Abgelöst

Nichts.

# Paket 72: 60 Besen-Skins (Auftrag 1b)

![Alle 60 in leichter Fahrt](Bilder.jpg)

## Einbauen

Nur Dateien, **kein Code**: `Einbau/v2/assets/besen/` in den gleichnamigen Ordner aus Paket 71 kopieren (120 neue Dateien, 44,5 MB: PC 28,5 MB, Brille 16,0 MB; Meshopt, noch ohne RWZ1). `besenbild.js` aus Paket 71 kennt Namen, Farben und Schweife schon.

- Aufruf wie bisher: `macheBesen('mythisch', 3)`, `skin` 1 bis 10. Dateiname `<rang>_<nr>.glb` und `<rang>_<nr>_mobil.glb`.
- Bitte **nicht alle in den Vorrat** nehmen. Ein Besen wiegt gepackt 0,2 bis 0,7 MB und wird beim ersten Aufruf geladen.
- Im Laden immer nur die sichtbaren Modelle anlegen (`dispose()` beim Weiterblättern).
- Es wird keine alte Datei abgelöst.

## Die Skins

Dreiecke für PC / Brille. Alle haben Sattel, pendelnde Steigbügel und drei eigene Bewegungen: Schweben, volle Fahrt und Schub.

### Gewöhnlich (`gewoehnlich`)

| Nr. | Name | Was ihn ausmacht | Dreiecke PC / Brille | Knochen Brille |
|---|---|---|---|---|
| 1 | Heubündel | Eine Heugabel mit Heuballen, Kornähren und Mohn. Auf dem Stiel fährt eine Feldmaus mit. | 23.5k / 10.6k | 27 |
| 2 | Kürbisnacht | Knorriger schwarzer Ast mit grinsendem Kürbis, in dem ein Licht flackert. Zwei Fledermäuse fliegen mit. | 17.5k / 7.0k | 32 |
| 3 | Pilzzweig | Bemooster Waldast voller Leuchtpilze, vorn ein großer Fliegenpilz mit einer Schnecke, hinten Farn. | 23.0k / 8.8k | 32 |
| 4 | Küchenbesen | Gedrechselter Stubenbesen mit rotem Lack, vorn eine Quietscheente, unten schwappt ein Eimer voll Schaum. | 17.9k / 6.8k | 23 |
| 5 | Strandgut | Gebleichtes Treibholz im Fischernetz, mit Seestern, Glaskugel und Muscheln. Vorn klappert eine Krabbe mit den Scheren, hinten wehen Algen. | 17.5k / 7.0k | 27 |
| 6 | Bienenkorb | Vorn ein Bienenkorb aus Stroh, aus dem Honig tropft. Fünf Bienen schwirren mit, der Schweif ist schwarz-gelb geringelt. | 22.7k / 9.1k | 38 |
| 7 | Bambuswind | Bambusrohr mit Papierlaterne und Klangspiel. Ein kleiner Panda hält sich vorn fest, der Schweif ist aus Bambuslaub. | 15.3k / 6.1k | 31 |
| 8 | Vogelnest | Blühender Apfelzweig mit einem Nest, in dem drei Küken die Schnäbel aufreißen. Die Mutter fliegt nebenher. | 21.2k / 8.1k | 31 |
| 9 | Zuckerstange | Eine riesige Zuckerstange mit Haken. Daran schaukelt ein Lebkuchenmann, hinten wehen Pfefferminzstangen und Zuckerwatte. | 19.2k / 8.4k | 26 |
| 10 | Vogelscheuche | Die Vogelscheuche fliegt selbst: Strohhut, Sackgesicht und zwei Ärmel, die im Wind schlagen. Auf dem Hut sitzt eine Krähe. | 20.0k / 8.3k | 42 |

### Selten (`selten`)

| Nr. | Name | Was ihn ausmacht | Dreiecke PC / Brille | Knochen Brille |
|---|---|---|---|---|
| 1 | Eisvogel | Ein Eisvogel schießt über den Bach: langer Schnabel, türkise Schwingen, die im Sturzflug anliegen, Rohrkolben am Stiel und ein Fisch, der hinterherspringt. | 25.3k / 7.6k | 30 |
| 2 | Flusslibelle | Der ganze Besen ist eine Libelle: riesige Facettenaugen, gegliederter Leib und vier schimmernde Flügel, die in Fahrt surren. | 15.7k / 5.1k | 31 |
| 3 | Wolkenbruch | Vorn ein Regenschirm, der sich in voller Fahrt schließt, hinten eine Gewitterwolke, aus der es regnet und blitzt. | 11.4k / 5.7k | 53 |
| 4 | Papierdrache | Ein bunter Lenkdrachen trägt den Besen. Hinten flattern lange Schleifenbänder, ein Schwarm gefalteter Kraniche schlägt mit den Flügeln. | 19.0k / 9.3k | 68 |
| 5 | Uhrwerk | Messing, Kupfer und Dampf: ein Uhrgesicht mit laufenden Zeigern, Zahnräder am Stiel, ein Aufziehschlüssel und Kessel mit Auspuffrohren. | 17.6k / 8.1k | 34 |
| 6 | Harfenklang | Vorn wächst aus dem Stiel eine goldene Harfe. Ihre Saiten schwingen, in Fahrt fliegen Noten heraus, und der Schweif ist aus Seidenbändern. | 17.5k / 8.2k | 58 |
| 7 | Koi | Ein Koi schwimmt durch die Luft: Kopf mit Barteln und klappendem Maul, Leib aus Schuppen, wehende Schleierflossen und Seerosen. | 13.7k / 5.3k | 48 |
| 8 | Frostkufe | Ein Rennschlitten für die Luft: zwei Eiskufen, ein Bug aus geschwungenem Silber mit drehender Schneeflocke, Schellen und ein Schweif aus Eiszapfen. | 21.4k / 11.7k | 34 |
| 9 | Feuerwerk | Auf eine große gestreifte Rakete sind kleinere geschnallt. Die Lunten glimmen, in voller Fahrt zünden alle Düsen, hinten sprühen Funkenräder. | 18.0k / 7.5k | 33 |
| 10 | Waldgeist | Ein Hirschgeist aus Holz und Moos mit leuchtendem Geweih. Kleine Baumgeister sitzen auf dem Stiel und drehen klappernd die Köpfe, der Schweif ist aus Laub und Licht. | 21.6k / 8.7k | 41 |

### Episch (`episch`)

| Nr. | Name | Was ihn ausmacht | Dreiecke PC / Brille | Knochen Brille |
|---|---|---|---|---|
| 1 | Spinnenkönigin | Acht Chitinbeine umklammern den Stiel und greifen in der Kurve nach. Der Hinterleib trägt eine leuchtende Sanduhr, der Schweif ist aus Spinnseide mit Tau. | 22.3k / 7.9k | 50 |
| 2 | Quallentraum | Eine leuchtende Qualle zieht den Besen: Ihr Schirm pumpt, lange Fangarme wehen am Stiel entlang, und hinten schweben kleine Quallen im Korallenschweif. | 22.8k / 8.1k | 61 |
| 3 | Sturmrufer | Eine Teslaspule als Besen: Kupferwicklung, Isolatoren und ein Blitzring vorn. In Fahrt springen Entladungen zwischen Kugel und Ringen. | 15.7k / 6.5k | 42 |
| 4 | Giftkessel | Ein brodelnder Hexenkessel hängt am Bug, eine Schlange windet sich um den Stiel und züngelt. Hinten klappern Phiolen, aus dem Schweif steigt grüner Dampf. | 23.5k / 9.4k | 36 |
| 5 | Kristallmine | Ein Grubenbesen: Spitzhacke am Bug, Kristalle wachsen aus dem Holz, eine kleine Lore mit Erz rollt auf Schienen hin und her, hinten glüht eine Druse. | 13.3k / 4.8k | 19 |
| 6 | Mondsichel | Eine große Silbersichel trägt eine schlafende Eule. Sterne hängen an Fäden, der Schweif ist aus Nachthimmel-Seide mit Sternbildern. | 16.8k / 8.1k | 55 |
| 7 | Geisterschiff | Ein kleines Geisterschiff: Rumpf mit Planken, Mast mit zerrissenem Segel, Schädel als Galionsfigur und grüne Laternen. Der Schweif ist Nebel und zerfetztes Tauwerk. | 22.5k / 9.5k | 45 |
| 8 | Rabenschwinge | Nachtschwarzer Rabe mit breiten Schwingen, die im Flug wirklich schlagen, violett schimmernden Federn und einem Amulett im Schnabel. | 29.9k / 7.9k | 30 |
| 9 | Neonpfeil | Hochglanz und Neonröhren: ein schnittiger Rennbesen mit Leuchtringen, die nacheinander aufblitzen, ausfahrenden Leitflossen und einem Lichtschweif. | 8.0k / 3.6k | 27 |
| 10 | Rosenkönigin | Ein lebender Rosenzweig mit einer riesigen Blüte, die sich in Fahrt ganz öffnet. Schmetterlinge begleiten ihn, der Schweif streut Blütenblätter. | 22.9k / 10.0k | 63 |

### Legendär (`legendaer`)

| Nr. | Name | Was ihn ausmacht | Dreiecke PC / Brille | Knochen Brille |
|---|---|---|---|---|
| 1 | Löwenherz | Ein goldener Löwe mit brennender Mähne. In voller Fahrt reißt er das Maul auf, streckt die Pranken nach vorn, und die Mähne steht in Flammen. | 36.9k / 10.9k | 56 |
| 2 | Pharao | Goldene Totenmaske mit Kobra und gestreiftem Kopftuch, Isis-Schwingen in Lapis und Türkis, dazu schwebende Ankh-Zeichen und ein Schweif aus Straußenfächern. | 30.9k / 10.6k | 28 |
| 3 | Samurai | Kriegshelm mit goldenen Hörnern und Dämonenmaske, der Stiel ist wie ein Schwertgriff gewickelt. Zwei Banner knattern im Wind, hinten blüht ein Kirschzweig. | 26.0k / 10.6k | 35 |
| 4 | Greif | Halb Adler, halb Löwe: wacher Adlerkopf mit Federohren, mächtige Schwingen, vorgestreckte Fänge und ein Löwenschwanz als Schweif. | 33.3k / 6.5k | 38 |
| 5 | Einhorn | Weißes Einhorn mit gedrehtem Leuchthorn. Mähne und Schweif wehen in allen Regenbogenfarben, dazu kleine Flügel und kreisende Sterne. | 28.3k / 8.5k | 63 |
| 6 | Wikinger | Ein kleines Drachenboot: geschnitzter Drachensteven, Rundschilde an der Bordwand und acht Ruder, die im Takt schlagen. In voller Fahrt rudern sie doppelt so schnell. | 28.3k / 11.2k | 40 |
| 7 | Rennturbine | Chrom, Nieten und drei Triebwerke: Die Schaufelräder drehen hoch, Klappen fahren aus, und hinten steht der Nachbrenner mit Stoßwellen im Strahl. | 13.6k / 6.3k | 29 |
| 8 | Karussell | Vorn dreht sich ein echtes Karussell: gestreiftes Dach, Lichterkette und vier Pferdchen, die auf und ab gehen. Hinten ziehen Ballons und Bänder. | 25.6k / 10.3k | 50 |
| 9 | Sonnenkrone | Eine lachende Sonne mit zwei gegenläufigen Strahlenkränzen. Sonnenblumen wachsen am Stiel und drehen sich zum Licht, der Schweif ist aus goldenen Blättern. | 18.4k / 7.2k | 32 |
| 10 | Krake | Ein großer Krake hält den Bug umschlungen. Acht Arme mit Saugnäpfen wehen am Stiel entlang, hinten blubbern eine Schatztruhe und Perlen im Tang. | 22.5k / 10.0k | 64 |

### Mythisch (`mythisch`)

| Nr. | Name | Was ihn ausmacht | Dreiecke PC / Brille | Knochen Brille |
|---|---|---|---|---|
| 1 | Seelensense | Die Sense des Todes: ein riesiges Blatt mit glühender Schneide, ein Kapuzenschädel, der einen ansieht, und gefangene Seelen, die um den Stiel kreisen. | 23.9k / 8.3k | 57 |
| 2 | Frostdrache | Weißer Eisdrache mit vier Flügeln, Kristallhörnern und einem Rückenkamm aus Eiszapfen. In voller Fahrt haucht er Frost. | 31.3k / 11.5k | 34 |
| 3 | Schwarzes Loch | Vorn frisst ein schwarzes Loch das Licht: Eine glühende Scheibe wirbelt darum, der Stiel zerbricht in Stücke, die hineingezogen werden, und Felsbrocken kreisen. | 13.8k / 6.5k | 41 |
| 4 | Vulkanherz | Ein schwebender Vulkan mit schlagendem Lavaherz in einem Käfig aus Basalt. Risse glühen im Takt, Lavabomben kreisen, und der Schweif tropft flüssiges Gestein. | 17.2k / 6.6k | 39 |
| 5 | Hydra | Fünf Schlangenhälse wachsen aus dem Bug, jeder Kopf bewegt sich für sich und schnappt zu. Hinten peitschen drei Schuppenschwänze. | 26.6k / 8.2k | 61 |
| 6 | Blutmond | Ein blutroter Mond in einer gotischen Dornenfassung. Fledermäuse kreisen um ihn, Blutstropfen fallen, und der Schweif ist ein zerrissener Umhang mit rotem Futter. | 24.5k / 9.1k | 67 |
| 7 | Zeitenwende | Eine Sanduhr, durch die leuchtender Sand rieselt und die sich beim Schub umdreht. Ringe mit Stundenzeichen drehen gegeneinander, hinten schweben Uhrzeiger im Sandstrom. | 20.1k / 7.0k | 36 |
| 8 | Leerenauge | Ein riesiges Auge schaut sich um, blinzelt und verengt in Fahrt die Pupille. Rundherum winden sich Fangarme, an deren Enden kleinere Augen sitzen. | 21.4k / 6.7k | 66 |
| 9 | Donnergott | Ein gewaltiger Götterhammer mit Knotenmuster, um den Blitze zucken. Der Stiel ist lederumwickelt, zwei Raben fliegen mit, der Schweif ist eine Gewitterfront. | 27.1k / 10.5k | 39 |
| 10 | Fenrir | Der Weltenwolf hat seine Ketten zerrissen: gesträubtes Nachtfell, Augen wie Eis, ein schnappendes Maul und Pranken. Die Kettenreste schlagen im Fahrtwind. | 28.9k / 11.6k | 50 |

### Göttlich (`goettlich`)

| Nr. | Name | Was ihn ausmacht | Dreiecke PC / Brille | Knochen Brille |
|---|---|---|---|---|
| 1 | Weltenbaum | Eine ganze Welt auf dem Bug: Aus einer schwebenden Insel wächst der Weltenbaum mit leuchtenden Früchten, ein Wasserfall stürzt über den Rand, Vögel und Lichter umkreisen die Krone. | 32.6k / 12.0k | 37 |
| 2 | Galaxie | Eine drehende Spiralgalaxie mit Tausenden Lichtpunkten. Planeten mit Ringen ziehen am Stiel vorbei, der Schaft ist Nachthimmel mit Sternbildern, hinten zieht ein Kometenschweif. | 21.3k / 8.8k | 27 |
| 3 | Seraph | Der höchste Engel: sechs mächtige weiße Schwingen, die nacheinander schlagen, brennende Räder voller Augen und ein großer Heiligenschein. Im Schub breitet er alle Flügel aus. | 38.8k / 9.4k | 36 |
| 4 | Regenbogenbrücke | Zwei Regenbögen springen von Wolke zu Wolke, einer vor und einer hinter dem Reiter. Sie schimmern in Wellen, vorn steht ein goldenes Tor, und hinten fließt der Regenbogen als breites Band davon. | 27.4k / 10.4k | 73 |
| 5 | Genesis | Ein Besen aus der Zeit vor allen Welten: Kein Teil berührt das andere. Weiße Segmente schweben um eine Lichtader, ziehen sich in Fahrt zusammen und sprengen beim Schub auseinander. | 11.1k / 6.2k | 66 |
| 6 | Phönixsonne | Ein Phönix aus reinem Sonnenfeuer: Schwingen, deren Federn in Flammen auslaufen, eine Sonne im Rücken und lange Schmuckfedern, die wie Kometen nachziehen. | 29.2k / 7.8k | 50 |
| 7 | Mondgöttin | Eine große silberne Mondsichel mit schlafendem Gesicht, Perlenschnüre und Glöckchen, die im Wind schwingen. Zwei weiße Hasen springen durch Wolken, dahinter weht ein Schleier aus Mondlicht. | 28.1k / 12.0k | 66 |
| 8 | Götterdämmerung | Das Ende der Götter: ein zerbrochenes Flammenschwert aus Goldsplittern, das der Zorn zusammenhält. Rabenschwingen aus Klingen, ein geborstener Schild als Mondfinsternis und ein brennender Himmel als Schweif. | 22.1k / 9.2k | 78 |
| 9 | Himmelsdrache | Ein langer Himmelsdrache, der sich um den Stiel windet und in Fahrt durch die Luft schlängelt. Geweih, Barthaare, wehende Mähne, vier Klauen, und in einer hält er die Perle. | 34.2k / 11.9k | 66 |
| 10 | Prisma | Reines Licht, gebrochen in allen Farben: ein großer geschliffener Diamant, aus dem Regenbogenstrahlen fächern, Kristallflügel aus schwebenden Scherben und ein Schweif aus Farbspektren. | 16.7k / 7.5k | 47 |
## Technik

- Drei bis vier Zeichenbefehle je Besen, keine neue Textur (Stoffe der Zauberstäbe).
- Brille im Mittel 8.400, höchstens 11.980 Dreiecke, 19 bis 78 Knochen. PC 8.000 bis 38.800 Dreiecke, höchstens 110 Knochen.
- Vom Sattel aus bleibt bei allen 60 der Blick nach vorn frei. Nichts geht durch den Reiter: Fahnen, Heiligenschein und Sonnen stehen vor dem Bauch oder hinter dem Rücken.

## Geprüft

- Alle 60 in Ruhe (PC und Brille), in Fahrt und aus der Sicht des Reiters (PC), dazu die Köpfe aus der Nähe (PC). Einige auch in Kurve und Schub. Keine Fehler in der Konsole.
- Alle 120 Dateien rechnerisch: je drei Bewegungen, Schleifen geschlossen, keine Sprünge. Gewollte Ausnahmen: Blitze (Mythisch 9, Episch 3) springen von Bild zu Bild, Noten und Tropfen setzen unsichtbar klein zurück, Göttlich 5 und 8 sprengen beim Schub schlagartig auseinander, und kleine Flügel (Bienen, Libelle, Falter) schlagen sehr schnell.
- **Nachtrag zu Paket 71:** Die sechs Grundformen habe ich in der endgültigen Brillenfassung erst jetzt angesehen, und zwar in Ruhe. In der README von Paket 71 steht das pauschaler. Fahrt, Kurve und Aufsteigen habe ich dort nur auf dem PC gesehen.
- Nicht geprüft: im laufenden Spiel, VR-Turbo, echte Quest.

## Neu bauen

Die Quellen liegen bei Paket 71: `cd ../71-besen/Quelle; BAU=<Ordner> python3 besenbau.py 'mythisch_*'`. Entwürfe in `g_1.py` (gewöhnlich) bis `g_6.py` (göttlich), Tiere und Zubehör in `besenwesen.py`. Danach packen mit `glb_pack_fein.mjs` (liegt jetzt dort bei): Lagen und UV 14 Bit, Normalen 8 Bit. Das ist der Packer, den schon Paket 71 benutzt hat; `glb_pack.mjs` in jener README ist ein Schreibfehler.

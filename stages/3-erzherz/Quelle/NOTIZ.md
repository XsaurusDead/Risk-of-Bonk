# Notizen zu Erzherz

- Wasserflächen (macht die Hauptsitzung, `wasser.js`): In der Kohlemine gibt es keine Wasserflächen als eigene Netze, nur Pfützen als Bodenabziehbilder. `world3.js`: Kachel der Pfütze wird um Zeile 133 gemalt, gesetzt werden sie um Zeile 574 (`d.k === 'pfuetze'`: Rechteck 2 × 0,8·s, Höhe knapp über der Sohle bei y ≈ 0,02, Drehung `d.rot`). Orte aus `layout3.js` Zeilen 303, 431 und 510 (`L.decals`, s = 0,5 bis 1,7).
- Wände, Böden und Decken bleiben im Raster von 0,8 m, werden aber feiner unterteilt und bekommen eigene Bilder mit Relief.
- Das Grubenlicht wird als Lichtfeld (3D-Textur) gebacken, damit alle Bausteine mit Textur, Relief und Fernstufen denselben Lampenschein tragen.
- Fels wird in den Spielfassungen gröber unterteilt als in Stage 1 (`gruben.fels`), weil bis zu 200 Steine zugleich im Bild stehen.
- Aufbau der Schale: `felsschale` teilt jedes Rasterviereck in 6 × 6 (PC) oder 3 × 3 (Quest) Felder und verschiebt sie mit einem ortsabhängigen Vektorrauschen, höchstens 0,2 m an den Stößen und 0,3 m an der Firste. Nahe an festen Teilen (`ruhig`) bleibt der Fels flach. Kollision und Wegfindung rechnen weiter mit dem alten Raster.
- Verdeckung: `sichtfeld` läuft bei jedem Schritt über 12 cm einmal mit 1080 Strahlen durch das Raster. Zellen, die kein Strahl trifft, werden nicht gezeichnet. Dadurch sinken die Dreiecke im Bild trotz feinerer Modelle.
- Zweite Formen (`spielart`): Fels, Tropfsteine, Kristalle, Pilze, Fässer und Kisten wechseln je nach Standort zwischen zwei oder drei Modellen. Ort, Maß und Kollision bleiben gleich.
- Zusätzliche Einrichtung (`kammern`): Feldbett, Kohleofen, Lampentisch, Grubentelefon, Uhr, Spitzhacke, Seil am Haken und Fahne stehen oder hängen an geraden Wänden breiter Räume. Sie sind reine Zierde ohne Kollision und nur mit dem neuen Kit da.
- Kohleflöz: Die alten Platten standen an der gedachten Streckenwand und schwebten in Kammern manchmal frei. Die neuen Meterstücke suchen den echten Fels bis 1,8 m dahinter, an Öffnungen entfallen sie.
- Lampenlicht: Die Farbe der Lampen ist im Lichtfeld um ein Viertel entsättigt und sehr helle Stellen werden gedämpft, sonst wirkt alles Holz orange und die Firste über den Lampen weiß.
- Rauch und Dampf der Maschinen: Nur die volle Fassung trägt Ballen als Netz. Im Spiel steigen weiche Teilchen auf (`rauchen`).
- Angriffe: eigene Ereignisse `ehring`, `ehstein`, `ehthud`, `ehroar`, `ehswing` in `level3.js`, damit andere Ebenen ihre Zeichen behalten. Der Wirbel in Raserei meldet sich als Angriff 6, damit der Doppelwirbel als Bewegung laufen kann. Schaden, Zeiten und Reichweiten sind unverändert.
- `view.js`: eine Zeile, `look.tod` gibt an, wie lange die eigene Sterbebewegung läuft, bevor sich die Figur auflöst.
- Offen für die Hauptsitzung: Pfützen auf der Sohle (`wasser.js`) kommen von dort. In `world3.js` ist dafür die Schleife über `L.decals` vorgesehen.
- Gleichtakt der Maschinen: `rfmove.js` versetzt den Takt nach dem Drehpunkt in der Welt, dadurch liefen Zahnräder auseinander. Ein 15. Wert in `extras.mov` (1) schaltet den Versatz ab. Für Uhr, Grubentelefon, Förderkorb, Portal und Geode setzt `erzherz.js` dasselbe beim Laden.
- Rundholz (`gruben.stempel`): Die Flächen zeigten nach innen, in den Einzeldateien war das Holz dadurch von außen durchsichtig. Im Kit fiel es nicht auf, weil dort nachträglich gedreht wird. Behoben und mit einer Zählung der Rückseiten über alle Modelle geprüft.
- `fauna.js`: Tiere mit der Bewegung `Putzen` putzen sich bei jeder zweiten Rast.
- Wandteile (Uhr, Grubentelefon, Seil am Haken, Fahne) haben ihre Schauseite bei −Z, die alten Teile und die Standmöbel bei +Z. `kammern` dreht sie passend.

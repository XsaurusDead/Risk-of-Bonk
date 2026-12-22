"""Verzeichnis der zehn Bilder für doku.py (Titel, Ort, Beschreibung)."""
import teile
for n, de, er, note in (
    ('Schloss', 'Schloss Mondfels', 'Gemälde schloss', 'Fenster gehen an und aus, Wolken ziehen vor dem Mond, ein kleiner Drache kreist, Fahnen wehen, ab und zu fällt eine Sternschnuppe'),
    ('Muehle', 'Mühle am Klarbach', 'Gemälde wiese, Fassung 3', 'Die Windmühle dreht sich, Schafe grasen und heben den Kopf, der Bach glitzert, Vögel und Wolken ziehen'),
    ('See', 'Abend am Schwanensee', 'Gemälde wiese, übrige Fassungen', 'Der Schornstein raucht, das Boot schaukelt, ein Schwan zieht mit seinen Jungen Kreise, das Abendlicht glitzert im Wasser'),
    ('Magier', 'Erzmagier Alwin', 'Gemälde portrait, Fassung 4', 'Atmet, blinzelt, schaut dem Spieler nach und winkt; die Eule auf der Schulter putzt sich, ein Buch schwebt aus dem Regal'),
    ('Zauberin', 'Sternhexe Liora', 'Gemälde portrait, Fassung 5', 'Atmet, blinzelt, schaut dem Spieler nach und winkt; der Zauberstab sprüht Funken'),
    ('Alchemist', 'Meister Tobin', 'Gemälde portrait, übrige Fassungen', 'Atmet, blinzelt, schaut dem Spieler nach und winkt; seine Tasse Tee dampft'),
    ('Mine', 'Die Silberader', 'Gemälde mine', 'Eine Lore fährt aus dem Stollen und zurück, Laternen pendeln und flackern, Kristalle funkeln, ein Zwerg hackt Funken aus der Ader'),
    ('Vulkan', 'Zorn des Aschenbergs', 'Gemälde lava, Fassung 4', 'Der Vulkan bricht aus, Lava fließt, Brocken und Funken fliegen, ein Feuerdrache kreist um die Aschewolke'),
    ('Drachenhort', 'Smargar träumt', 'Gemälde lava, übrige Fassungen', 'Der Drache schläft auf seinem Gold, atmet, zuckt mit dem Schwanz und öffnet ein Auge, wenn man nah herantritt'),
    ('Sternkarte', 'Karte der Wandelsterne', 'Gemälde sterne', 'Sieben Planeten kreisen um eine goldene Sonne, sechs Sternbilder zeichnen sich nach und werden zu Tieren aus Licht')):
    teile.REG[n] = dict(gruppe='Porträts' if n in ('Magier', 'Zauberin', 'Alchemist') else 'Karten' if n == 'Sternkarte' else 'Landschaften' if n in ('Schloss', 'Muehle', 'See') else 'Abenteuer', de=de, ersetzt=er, note=note, kit='kit', k={})

# Numeric tables for generated comparison questions ("Welches ist größer?", "Was war zuerst?") and logic puzzles.

# (country, population in millions, area in 1000 km²)
COUNTRY_STATS = [
    ("Deutschland", 84, 357), ("Frankreich", 68, 644), ("Italien", 59, 301), ("Spanien", 48, 506), ("Polen", 38, 313),
    ("Großbritannien", 68, 244), ("Niederlande", 18, 42), ("Belgien", 12, 31), ("Österreich", 9, 84), ("die Schweiz", 9, 41),
    ("Schweden", 11, 450), ("Norwegen", 6, 385), ("Finnland", 6, 338), ("Dänemark", 6, 43), ("Portugal", 10, 92),
    ("Griechenland", 10, 132), ("Tschechien", 11, 79), ("Ungarn", 10, 93), ("Rumänien", 19, 238), ("die Ukraine", 37, 604),
    ("Russland", 144, 17098), ("die Türkei", 85, 784), ("die USA", 335, 9834), ("Kanada", 40, 9985), ("Mexiko", 129, 1964),
    ("Brasilien", 216, 8516), ("Argentinien", 46, 2780), ("Kolumbien", 52, 1142), ("Chile", 20, 756), ("Peru", 34, 1285),
    ("China", 1410, 9597), ("Indien", 1430, 3287), ("Japan", 124, 378), ("Südkorea", 52, 100), ("Indonesien", 278, 1905),
    ("Pakistan", 240, 796), ("Bangladesch", 173, 148), ("Vietnam", 99, 331), ("Thailand", 72, 513), ("die Philippinen", 117, 300),
    ("der Iran", 89, 1648), ("Saudi-Arabien", 37, 2150), ("Ägypten", 113, 1002), ("Nigeria", 224, 924), ("Äthiopien", 127, 1104),
    ("Südafrika", 60, 1221), ("Kenia", 55, 580), ("Algerien", 46, 2382), ("Marokko", 38, 447), ("Australien", 26, 7692),
    ("Neuseeland", 5, 268), ("Island", 0.4, 103), ("Irland", 5, 70), ("Kasachstan", 20, 2725), ("die Mongolei", 3, 1564),
]

# (river, length in km)
RIVER_LENGTHS = [
    ("Nil", 6650), ("Amazonas", 6400), ("Jangtse", 6300), ("Mississippi-Missouri", 6275), ("Jenissei", 5539), ("Gelber Fluss", 5464),
    ("Ob", 5410), ("Kongo", 4700), ("Amur", 4444), ("Lena", 4400), ("Mekong", 4350), ("Niger", 4200), ("Wolga", 3530),
    ("Indus", 3180), ("Donau", 2850), ("Ganges", 2510), ("Euphrat", 2800), ("Sambesi", 2574), ("Dnepr", 2201), ("Rhein", 1233),
    ("Elbe", 1094), ("Loire", 1006), ("Tajo", 1007), ("Weichsel", 1047), ("Oder", 866), ("Seine", 777), ("Themse", 346), ("Po", 652),
    ("Main", 527), ("Weser", 452), ("Mosel", 544), ("Rhône", 812), ("Ebro", 930), ("Tiber", 405), ("Colorado", 2334), ("Murray", 2508),
]

# (mountain, height in m)
MOUNTAINS = [
    ("Mount Everest", 8849), ("K2", 8611), ("Kangchendzönga", 8586), ("Lhotse", 8516), ("Makalu", 8485), ("Cho Oyu", 8188),
    ("Aconcagua", 6961), ("Denali", 6190), ("Kilimandscharo", 5895), ("Elbrus", 5642), ("Mont Blanc", 4808), ("Matterhorn", 4478),
    ("Dufourspitze", 4634), ("Großglockner", 3798), ("Zugspitze", 2962), ("Mount Fuji", 3776), ("Ätna", 3357), ("Olympus", 2918),
    ("Triglav", 2864), ("Watzmann", 2713), ("Mount Kosciuszko", 2228), ("Ben Nevis", 1345), ("Brocken", 1141), ("Feldberg", 1493),
    ("Puncak Jaya", 4884), ("Mount Kenya", 5199), ("Pico de Orizaba", 5636), ("Chimborazo", 6263), ("Vinson-Massiv", 4892), ("Mount Cook", 3724),
]

# (planet, diameter in km, moons (known, rounded), distance to sun in million km)
PLANET_STATS = [
    ("Merkur", 4879, 0, 58), ("Venus", 12104, 0, 108), ("Erde", 12742, 1, 150), ("Mars", 6779, 2, 228),
    ("Jupiter", 139820, 95, 778), ("Saturn", 116460, 146, 1434), ("Uranus", 50724, 28, 2871), ("Neptun", 49244, 16, 4495),
]

# (animal, top speed in km/h)
ANIMAL_SPEEDS = [
    ("Gepard", 110), ("Wanderfalke (Sturzflug)", 320), ("Gabelbock", 88), ("Löwe", 80), ("Strauß", 70), ("Hase", 70), ("Windhund", 70),
    ("Pferd", 70), ("Känguru", 70), ("Zebra", 64), ("Hausкatze", 48), ("Elefant", 40), ("Mensch (Sprint)", 37), ("Schwarzbär", 48),
    ("Krokodil (an Land)", 17), ("Schwein", 17), ("Huhn", 14), ("Faultier", 0.3), ("Schnecke", 0.05), ("Schildkröte (Riesenschildkröte)", 0.4),
    ("Delfin", 55), ("Segelfisch", 110), ("Weißer Hai", 56), ("Pinguin (im Wasser)", 36), ("Mauersegler", 110), ("Stubenfliege", 8),
]
ANIMAL_SPEEDS = [(a.replace("Hausкatze", "Hauskatze"), s) for a, s in ANIMAL_SPEEDS]

# (building, height in m)
BUILDINGS = [
    ("Burj Khalifa", 828), ("Shanghai Tower", 632), ("One World Trade Center", 541), ("Taipei 101", 508), ("Petronas Towers", 452),
    ("Empire State Building", 443), ("Eiffelturm", 330), ("Berliner Fernsehturm", 368), ("Ulmer Münster", 162), ("Kölner Dom", 157),
    ("Freiheitsstatue (mit Sockel)", 93), ("Big Ben (Elizabeth Tower)", 96), ("Cheops-Pyramide", 139), ("Schiefer Turm von Pisa", 56),
    ("Brandenburger Tor", 26), ("Commerzbank Tower", 259), ("Tokyo Skytree", 634), ("CN Tower", 553), ("Space Needle", 184), ("Atomium", 102),
]

# (name, born, died or None, what) – for "Wer wurde zuerst geboren?" and "Wer lebte zur Zeit von …?"
PEOPLE = [
    ("Leonardo da Vinci", 1452, 1519, "Maler und Erfinder"), ("Michelangelo", 1475, 1564, "Bildhauer"), ("Galileo Galilei", 1564, 1642, "Astronom"),
    ("William Shakespeare", 1564, 1616, "Dichter"), ("Isaac Newton", 1643, 1727, "Physiker"), ("Johann Sebastian Bach", 1685, 1750, "Komponist"),
    ("Wolfgang Amadeus Mozart", 1756, 1791, "Komponist"), ("Ludwig van Beethoven", 1770, 1827, "Komponist"), ("Johann Wolfgang von Goethe", 1749, 1832, "Dichter"),
    ("Friedrich Schiller", 1759, 1805, "Dichter"), ("Napoleon Bonaparte", 1769, 1821, "Feldherr"), ("Charles Darwin", 1809, 1882, "Naturforscher"),
    ("Karl Marx", 1818, 1883, "Philosoph"), ("Otto von Bismarck", 1815, 1898, "Politiker"), ("Vincent van Gogh", 1853, 1890, "Maler"),
    ("Marie Curie", 1867, 1934, "Physikerin"), ("Albert Einstein", 1879, 1955, "Physiker"), ("Pablo Picasso", 1881, 1973, "Maler"),
    ("Franz Kafka", 1883, 1924, "Schriftsteller"), ("Charlie Chaplin", 1889, 1977, "Schauspieler"), ("Walt Disney", 1901, 1966, "Filmproduzent"),
    ("Frida Kahlo", 1907, 1954, "Malerin"), ("Nelson Mandela", 1918, 2013, "Politiker"), ("Queen Elizabeth II.", 1926, 2022, "Königin"),
    ("Martin Luther King", 1929, 1968, "Bürgerrechtler"), ("Neil Armstrong", 1930, 2012, "Astronaut"), ("Stephen Hawking", 1942, 2018, "Physiker"),
    ("Steve Jobs", 1955, 2011, "Unternehmer"), ("Michael Jackson", 1958, 2009, "Sänger"), ("Johannes Gutenberg", 1400, 1468, "Erfinder"),
    ("Martin Luther", 1483, 1546, "Reformator"), ("Christoph Kolumbus", 1451, 1506, "Seefahrer"), ("Karl der Große", 747, 814, "Kaiser"),
    ("Julius Caesar", -100, -44, "Feldherr"), ("Kleopatra", -69, -30, "Königin"), ("Aristoteles", -384, -322, "Philosoph"), ("Alexander der Große", -356, -323, "König"),
    ("Augustus", -63, 14, "Kaiser"), ("Dschingis Khan", 1162, 1227, "Herrscher"), ("Marco Polo", 1254, 1324, "Händler"), ("Jeanne d'Arc", 1412, 1431, "Heldin"),
    ("Rembrandt", 1606, 1669, "Maler"), ("Friedrich der Große", 1712, 1786, "König"), ("George Washington", 1732, 1799, "Präsident"), ("Abraham Lincoln", 1809, 1865, "Präsident"),
    ("Sigmund Freud", 1856, 1939, "Psychoanalytiker"), ("Nikola Tesla", 1856, 1943, "Erfinder"), ("Thomas Edison", 1847, 1931, "Erfinder"), ("Mahatma Gandhi", 1869, 1948, "Freiheitskämpfer"),
    ("Astrid Lindgren", 1907, 2002, "Schriftstellerin"), ("Alan Turing", 1912, 1954, "Mathematiker"), ("Anne Frank", 1929, 1945, "Tagebuchschreiberin"), ("Elvis Presley", 1935, 1977, "Sänger"),
]

"""Halle: Säulenwände, Sockel im Lavasee, Kettenzüge."""
from formen import *
from m_basalt import _deckung

G = 'Halle'


def _hallenwand(a, seed, B=11.0):
    """Wandstück der Halle, 11 m breit, bis 34 m hoch. Vorderseite +z bei z = 0, Fuß unter dem Lavaspiegel (y = -3)."""
    g = g_(seed); x = -B / 2; i = 0
    while x < B / 2:   # drei Reihen Orgelpfeifen, nach hinten höher
        r = g.uniform(0.75, 1.15); f = 0.5 + 0.5 * np.sin(i * 1.3 + seed); a += saeule(13 + 9 * f + g.uniform(-2, 2), r, 6, seed * 31 + i, y0=-3, kopf='schraeg' if i % 3 else 'bruch', fein=0.32, fuss=0).t(x, 0, -0.4 - g.uniform(0, 0.8)); a += saeule(24 + 7 * np.sin(i * 0.9 + seed) + g.uniform(-2, 2), r * 1.05, 6, seed * 37 + i, y0=-3, kopf='schraeg', fein=0.25, fuss=0).t(x + r * 0.6, 0, -2.0 - g.uniform(0, 0.5))
        if i % 2 == 0: a += saeule(3.4 + g.uniform(0, 5.0), r * 0.92, 6, seed * 41 + i, y0=-3, kopf='bruch', fein=0.5, fuss=0).t(x + 0.4, 0, 0.9 + g.uniform(0, 0.8))
        x += r * 1.62; i += 1
    for k in range(4): a += saeule(10 + g.uniform(0, 6), g.uniform(0.8, 1.1), 6, seed * 43 + k, y0=22 + 3 * k % 5, unten=True, kopf='bruch', fein=0.3, fuss=0).t(-B / 2 + (k + 0.5) * B / 4, 0, -1.2)   # hängende Säulen darüber


@modell('Hallenwand1', 'Säulenwand der Halle', G, ersetzt='Hallenwand (Code)', stufen=1, ao=2.5, boden=False, note='Elf Meter breite Wand aus Basaltsäulen, bis 34 m hoch; darüber hängen gebrochene Säulen aus der Kuppel.')
def hallenwand1(a): _hallenwand(a, 4)
@modell('Hallenwand2', 'Säulenwand der Halle, gestuft', G, ersetzt='Hallenwand (Code)', stufen=1, ao=2.5, boden=False, note='Zweite Fassung mit anderer Säulenfolge.')
def hallenwand2(a): _hallenwand(a, 9)
@modell('Hallenwand3', 'Säulenwand der Halle, hoch', G, ersetzt='Hallenwand (Code)', stufen=1, ao=2.5, boden=False, note='Dritte Fassung.')
def hallenwand3(a): _hallenwand(a, 15)


@modell('Sockel', 'Säulensockel', G, ersetzt='GK_Saum', stufen=2, ao=0.6, boden=False, note='Säulengruppe als Unterbau im Lavasee: Oberkante y = 0, Radius 1, reicht 6,5 m nach unten.')
def sockel(a):
    g = g_(7)
    for i, (x, z, d) in enumerate(waben(0.78, 0.34, 7, 0.03)): a += saeule(6.5 - (0 if d < 0.55 else g.uniform(0.05, 0.5) if d < 0.8 else g.uniform(0.6, 2.2)), 0.335, 6, 800 + i, y0=-6.5, kopf='flach' if d < 0.55 else 'bruch', fein=0.6, fuss=0).t(x, 0, z)


@modell('Thronfels', 'Fels des Throns', G, ersetzt='GK_Saum', stufen=2, ao=1.0, boden=False, note='Insel aus rund neunzig Basaltsäulen (Radius 10) unter dem Thron, zum Rand hin abgestuft.')
def thronfels(a):
    g = g_(17)
    for i, (x, z, d) in enumerate(waben(9.6, 1.02, 17, 0.03)): t = 0 if d < 7.6 else g.uniform(0.3, 1.2) if d < 8.8 else g.uniform(1.4, 2.9); a += saeule(4.6 - t, 1.005, 6, 850 + i, y0=-4.6, kopf='flach' if t == 0 else 'bruch', fein=0.35, fuss=0).t(x, g.uniform(-0.05, 0) if t == 0 else 0, z)
    if nah(): a += risse_auf(a.fest, (0, 1, 0.01), [[(np.cos(w) * 4.5, np.sin(w) * 4.5), (np.cos(w + 0.2) * 6.5, np.sin(w + 0.2) * 6.5), (np.cos(w) * 9, np.sin(w) * 9)] for w in (0.5, 1.6, 2.6, 3.9, 5.2)], 0.22, 17, 0.02, 0.25)


@modell('Kettenzug', 'Ankerkette', G, ersetzt='GK_Kette', stufen=2, ao=0.6, boden=False, note='22 m lange Ankerkette, an der die Räder unter der Kuppel hängen.')
def kettenzug(a): a += kette(22.0, 1.55, 1.0, 0.20, FE, 5, 9)

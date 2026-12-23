"""Einzelmodelle in voller Fassung und Verzeichnis.  python3 fertig.py   (BAU und RW wie in ANLEITUNG.md; vorher bauen.py und bilder.py)
Modelle/SW_<Name>.glb sind zum Ansehen: übliche Eckenfarben, je bewegtem Teil ein Knoten, Clip „Idle“. Im Spiel zeichnet sternenwerk.js dieselben Formen mit eigenem Shader."""
import bilder, struct
from bauen import *
ST = os.path.join(HIER, '..')
TITEL = {'Rahmen': ('Tafelrahmen', 'Tafeln', 'Goldleiste mit Perlstab, Kordel und Emailkehle, Armillarsphäre als Krone, sieben Mondphasen am Fuß, Sonne und Mond an den Seiten', 'Ringe drehen sich, Ketten pendeln, ein Licht läuft um die Kehle'),
         'Knopf': ('Knopf', 'Tafeln', 'Goldrand mit zwei Steinen; passt sich im Spiel jeder Breite und Höhe an', 'hebt sich beim Zeigen, sinkt beim Drücken'), 'Siegel': ('Runensiegel', 'Tafeln', 'Goldring mit Teilkreis und vier Steinen, umfasst Zeichen und Runen', 'dreht sich, beim Zeigen schneller'),
         'Edelstein': ('Edelstein', 'Tafeln', 'Geschliffener Stein in Krallenfassung für Stufen und Erfolge', 'funkelt'), 'Roehre': ('Glasröhre', 'Tafeln', 'Fortschritt als Flüssigkeit in Gold gefasst', 'Blasen steigen, die Oberfläche schwankt'),
         'Schiene': ('Armschiene', 'Anzeigen', 'Lederstulpe mit drei Glasröhren für Leben, Ausdauer und Mana, Zeichen aus Edelstein, zwei Zahnräder', 'Flüssigkeit schwappt mit der Hand, das Herz schlägt'), 'Schwingen': ('Ansage-Schwingen', 'Anzeigen', 'Medaillon mit 22 Federn und zwei Zierleisten, rahmt jede Ansage', 'klappt Feder für Feder auf und wieder zu'),
         'Bossbalken': ('Boss-Balken', 'Lebensbalken', 'Glasröhre mit Drachenhörnern, Krone, Namensschild und Phasenring bei halbem Leben', 'Flüssigkeit schwankt bei Treffern, der Phasenring blitzt auf und glüht danach'), 'Minibalken': ('Miniboss-Balken', 'Lebensbalken', 'Silberne Fassung mit Klingen und blauen Steinen', 'Flüssigkeit schwankt bei Treffern'),
         'Kleinbalken': ('Gegner-Balken', 'Lebensbalken', 'Kleine Röhre über gewöhnlichen Gegnern', 'Flüssigkeit schwankt bei Treffern'), 'Zeiger': ('Zeigerstern', 'Anzeigen', 'Kristallstern im Goldring, zeigt die Stelle auf einer Tafel', 'dreht sich, springt beim Drücken'), 'Emblem': ('Astrolabium', 'Startmenü', 'Zeichen des Spiels in Ladeanzeige und Startmenü', 'zwei Reifen und der Stern drehen sich')}
ERSETZT = {'Rahmen': 'gemalter Rahmen aller Tafeln', 'Knopf': 'gemalte Knöpfe', 'Siegel': 'gemalte Ringe', 'Edelstein': 'gemalte Punkte', 'Roehre': 'gemalte Balken', 'Schiene': 'Armschiene (330 Dreiecke) mit gemalten Balken', 'Schwingen': 'gemaltes Banner', 'Bossbalken': 'zwei Rechtecke und Text', 'Minibalken': 'zwei Rechtecke und Text', 'Kleinbalken': 'zwei Rechtecke', 'Zeiger': 'Lichtpunkt', 'Emblem': 'Sternzeichen'}


def stelle_auf(n, f):
    """Bausteine, die der Shader aufzieht (Knopf, Röhre), in fester Größe hinstellen."""
    P = f['P'].astype(float).copy(); a = np.round((f['T'][:, 2:4] / 255 * 2 - 1) * 2) / 2
    if n == 'Knopf': P[:, :2] += a * [.12, .040]
    if n == 'Roehre': P[:, 0] += a[:, 0] * 9
    f['P'] = P; return f
def farben(f):
    """Flüssigkeit, Steine und Knopffläche bekommen ihre Farbe im Spiel erst vom Shader."""
    C = f['C'].copy(); art = f['T'][:, 1].astype(int); q = np.round(f['T'][:, 3] / 64).astype(int); fl = art == FLUESS
    for k, c in ((0, '#ff3a52'), (1, '#ffb638'), (2, '#3aa8ff'), (3, '#ff3a42')): C[fl & (q == k)] = lin(c)
    C[art == FLAECHE] = lin('#1c3c5c'); C[art == SCHEIBE] = lin('#0d2238'); f['C'] = C; return f
def einzel(n):
    if n == 'Emblem': setze('voll'); kern.R = np.random.default_rng(7); s = bilder.b_emblem().fertig(); s.name = n
    else: s = stueck(n, 'voll')
    f = s.fassung(None, 0, 'voll'); f = farben(stelle_auf(n, f)); art = f['T'][:, 1].astype(int); f['F'] = f['F'][~np.isin(art[f['F'][:, 0]], (SCHEIN, STAUB))]; os.makedirs(f'{ST}/Modelle', exist_ok=True); p = f'{ST}/Modelle/SW_{n}.glb'
    if n in ('Siegel', 'Edelstein', 'Zeiger', 'Roehre'): f['P'] = f['P'] * .06
    v = kern.einzeln(s, p, f, takt=10, vs='SW', kiste=False, matt=lambda a: np.where(np.isin(a, (GLUT, FLUESS, FUNKE_, LAUF)), 1, np.where(np.isin(a, (GOLD, SILBER)), 2, 0))); u = np.unique(v['F']); print(n, len(v['F']), os.path.getsize(p) // 1024, 'KB', flush=True)
    b = open(p, 'rb').read(); j = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]]); cl = {a['name']: round(max(j['accessors'][x['input']]['max'][0] for x in a['samplers']), 2) for a in j.get('animations', [])}; Z = pickle.load(open(f'{BAU}/{n}.pkl', 'rb'))[2] if n != 'Emblem' else {}
    t = TITEL[n]; return dict(name='SW_' + n, titel=t[0], gruppe=t[1], ersetzt=ERSETZT[n], beschreibung=t[2], bewegung=t[3], clips=list(cl), dauer=cl, imSpiel=0, dreiecke=dict(einzeln=len(v['F']), pc=Z.get('pc'), quest=Z.get('q')), datei=f'Modelle/SW_{n}.glb', kb=round(os.path.getsize(p) / 1024), min=v['P'][u].min(0).round(4).tolist(), max=v['P'][u].max(0).round(4).tolist(), einfaerbbar=False)


if __name__ == '__main__':
    A = [einzel(n) for n in TITEL]; json.dump(dict(paket='Sternenwerk', fuer='Runenwächter 2, alle Tafeln und Anzeigen', einheiten='Meter, Y oben, Vorderseite +Z', modelle=A), open(f'{ST}/manifest.json', 'w'), ensure_ascii=False, indent=1); print(len(A), 'Modelle', sum(m['dreiecke']['einzeln'] for m in A), 'Dreiecke')

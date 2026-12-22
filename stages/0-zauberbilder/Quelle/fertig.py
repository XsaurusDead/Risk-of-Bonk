"""Füllt doku.json und Bilder/ aus den Hub-Läufen (Protokolle und Bilder von zbhub.cjs):  python3 fertig.py <Ordner der Bilder> <Ordner der Protokolle>"""
import os, re, sys, json
from PIL import Image
HIER = os.path.dirname(os.path.abspath(__file__)); BILD, LOG = sys.argv[1:3]
TITEL = dict(Schloss='Schloss Mondfels', Muehle='Mühle am Klarbach', See='Abend am Schwanensee', Magier='Erzmagier Alwin', Zauberin='Sternhexe Liora', Alchemist='Meister Tobin', Mine='Die Silberader', Vulkan='Zorn des Aschenbergs', Drachenhort='Smargar träumt', Sternkarte='Karte der Wandelsterne', treppe='Treppe links in der Halle', treppe2='Treppe rechts in der Halle')
def lies(n): return {m[1]: json.loads(m[2]) for m in re.finditer(r'^(\w+) \d+s (\{.*\})$', open(f'{LOG}/{n}').read(), re.M)}
alt, pc, q = (lies(f'hub{n}.log') for n in ('alt', 'end', 'endq')); D = json.load(open(HIER + '/doku.json')); os.makedirs(HIER + '/../Bilder', exist_ok=True)
D['raeume'] = {n.lower(): t for n, t in TITEL.items()}; D['sicht'] = [[TITEL[n]] + [w for z in (alt, pc, q) for w in (z[n]['tri'], z[n]['calls'])] for n in TITEL]
for n in TITEL:
    for v, k in (('zbalt', 'vorher'), ('zbend', 'nachher')):
        im = Image.open(f'{BILD}/{v}_{n}.png').convert('RGB'); g = 90; z = f'{HIER}/../Bilder/{n.lower()}_{k}.jpg'
        while True:
            im.save(z, quality=g, optimize=True)
            if os.path.getsize(z) <= 400_000: break
            g -= 5
D['text'] = '<h2>So lebt ein Bild</h2><p>Hinter jedem Rahmen liegt eine kleine Welt mit echter Tiefe. Gehst du einen Schritt zur Seite, verschiebt sich der Blick wie an einem Fenster.</p><p>Die drei Porträts atmen, blinzeln und sehen dir nach. Kommst du näher als etwa drei Meter, winken sie. Der Drache schläft und öffnet ab und zu ein Auge.</p><p>Was im Spiel der Shader rechnet, fehlt in dieser Galerie: fließendes Wasser, Lava, Rauch, Flackern und die wandernden Sternbilder.</p><p>Auf einer echten Brille sind die Bilder noch nicht getestet.</p>'
json.dump(D, open(HIER + '/doku.json', 'w'), ensure_ascii=False, indent=1); [print(r) for r in D['sicht']]

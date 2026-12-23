"""Schreibt v2/js/prunkdaten.js: Titel, Beschreibung, Effekte und Farben aller Prunk-Skins aus den Rezepten.
Aufruf: python3 prunkdaten.py <Ordner mit bilder.json> <Zieldatei>"""
import sys, os, glob, json, importlib
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HIER]
import prunk
for f in sorted(glob.glob(f'{HIER}/k_*.py')): importlib.import_module(os.path.basename(f)[:-3])
from rezept import REZ
B = json.load(open(sys.argv[1] + '/bilder.json')); Z = ['// Aus stages/19-prunkskins/Quelle/prunkdaten.py erzeugt, nicht von Hand ändern.', '// Je Skin: Titel, Beschreibung, Bodenkreis, Teilchen, Laufspur, Zauberstoß, Schillern und die Farben [Rand, Glut, Kern, Zweitfarbe].',
     'export const TEILE = ' + json.dumps(B['teile'], ensure_ascii=False) + ';', '// Bodenkreise mit der Zahl ihrer Wiederholungen je Umlauf', 'export const KREISE = ' + json.dumps(B['kreise']) + ';', 'export const PRUNK = {']
gemischt = lambda a, b, k=.55: '#' + ''.join(f'{round(int(a[i:i + 2], 16) * (1 - k) + int(b[i:i + 2], 16) * k):02x}' for i in (1, 3, 5))
for k, r in REZ.items():
    p, x = r['p'], r['fx']; f = [p[q].lower() if q in p else gemischt(p['G'], p['A']) for q in ('F', 'G', 'GH', 'M')]
    Z.append(f"  {k}: " + '{ ' + f"titel: {json.dumps(r['titel'], ensure_ascii=False)}, text: {json.dumps(r['text'], ensure_ascii=False)}, boden: '{x['boden']}', teil: '{x['teil']}', spur: '{x['spur']}', stoss: '{x['stoss']}'" + (', schiller: 1' if x.get('schiller') else '') + ', f: ' + json.dumps(f).replace('"', "'") + ' },')
open(sys.argv[2], 'w').write('\n'.join(Z) + '\n};\n'); print(len(REZ), 'Skins')

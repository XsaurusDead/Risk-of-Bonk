"""fertig3.py – trägt Messwerte in Quelle/doku.json ein, legt Vorher-nachher-Bilder an und führt die Kreaturenlisten der Helfer zusammen."""
import json, re, os, sys
from PIL import Image
S = '/tmp/claude-0/s/770833075347/scratchpad'; B = S + '/bau3'; M = '/home/user/Risk-of-Bonk/stages/3-erzherz'; D = json.load(open(M + '/Quelle/doku.json'))
ORTE = [('start', 'Eingang'), ('winde', 'Maschinenkammer'), ('geode', 'Geodenkammer'), ('lore', 'Lorenstrecke'), ('bruecke', 'Schlucht mit Brücke'), ('halle', 'Halle des Wächters'), ('strecke', 'Alte Strecke'), ('floez', 'Kohleflöz'), ('stapel', 'Holzlager'), ('bohrer', 'Bohrkammer'), ('korb', 'Förderkorb')]
def lese(f, welt):   # f: Bericht von b3.sh, welt: pc7 oder q7
    Z = {}; da = False
    for l in open(f'{B}/{f}.log'):
        if l.startswith('Welt'): da = l.split()[1] == welt
        m = re.match(r'(\w+) \d+s (\{.*\})', l)
        if m and da: d = json.loads(m[2]); Z[m[1]] = (d['tri'], d['calls'])
    return Z
ALT = {'start': (73500, 29), 'winde': (79900, 20), 'geode': (9800, 11), 'lore': (81600, 22), 'bohrer': (86200, 39), 'bruecke': (95500, 27), 'halle': (22900, 15), 'strecke': (89000, 26), 'korb': (26800, 26), 'stapel': (84700, 37), 'floez': (90400, 38)}
pc, q = lese(sys.argv[1], 'pc7'), lese(sys.argv[2], 'q7')
D['sicht'] = [[t, *ALT[k], *pc[k], *q[k]] for k, t in ORTE if k in pc and k in q]; print(*D['sicht'], sep='\n')
json.dump(D, open(M + '/Quelle/doku.json', 'w'), ensure_ascii=False, indent=1)
os.makedirs(M + '/Bilder', exist_ok=True)
for k in D['raeume']:
    for v, art in ((f'e0a7_{k}', 'vorher'), (f'{sys.argv[3]}_{k}', 'nachher')):
        I = Image.open(f'{S}/outh/{v}.png').convert('RGB'); g = 90; z = f'{M}/Bilder/{k}_{art}.jpg'
        while True:
            I.save(z, quality=g, optimize=True)
            if os.path.getsize(z) < 390e3: break
            g -= 6
K = {}
for o in ('bau3_a1', 'bau3_a2'):
    p = f'{S}/{o}/kreaturen.json'
    if os.path.exists(p): K.update(json.load(open(p)))
json.dump(K, open(B + '/kreaturen.json', 'w'), ensure_ascii=False, indent=1); print('Kreaturen', *K)

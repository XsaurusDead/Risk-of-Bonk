"""Schreibt README.md aus manifest.json (python3 Quelle/readme.py)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
m = json.load(open(os.path.join(ROOT, 'manifest.json')))
groups = {}
for x in m['modelle']: groups.setdefault(x['gruppe'], []).append(x)
modtab = '\n'.join(f"| {g} ({len(xs)}) | " + ', '.join(x['titel'] for x in xs) + ' |' for g, xs in groups.items())
desc = {'MummyGuard': ('mumie', 'Mumie', 'Wankt langsam, schlägt mit Binden; kann aus dem Sarg steigen (Rise)'),
        'SandScorpion': ('sandskorpion', 'Sandskorpion', 'Springt an, sticht und kneift; bricht aus dem Sand (Emerge)'),
        'SandCobra': ('wuestenkobra', 'Wüstenkobra', 'Spuckt Gift im Bogen (w4gift), beißt aus der Nähe'),
        'DesertJackal': ('schakal', 'Schakal', 'Schneller Rudeljäger mit Goldkragen, heult'),
        'TombWraith': ('grabgeist', 'Grabgeist', 'Schwebender Fluchgeist, schießt Flüche (w4fluch), kratzt'),
        'TombGuardian': ('grabwaechter', 'Grabwächter', 'Anubis-Krieger mit Chepesch und Horus-Schild'),
        'SandGolem': ('sandgolem', 'Sandgolem', 'Mini-Boss aus Sandstein mit Sonnenkern: Faust, Stampfen, Brüllen'),
        'SwarmScarab': ('skarabaeus_klein', 'Skarabäus', 'Schwarmkäfer, vom Boss gerufen'),
        'ScarabKing': ('skarabaeus', 'Kheret, der Skarabäuskönig', 'Endgegner: Riesenkäfer mit Goldscheren, Krone und Sonnenscheibe'),
        'Fennec': ('fennek', 'Fennek', 'Tier (Critter), läuft, frisst')}
ct = []
for c in m['kreaturen']:
    k, n, d = desc[c['name']]
    ct.append(f"| `{k}` | {n} | `{c['name']}.glb` | {c['hoehe']} m | {c['dreiecke']} | {', '.join(c['clips'])} | {d} |")
ft = []
for f in m['angriffe']:
    phases = ', '.join(f"{k} {v['duration']} s" for k, v in f['clips'].items())
    ft.append(f"| `{f['id']}` | {f['name']} | {f['nutzer']} | {phases} | {f['beschreibung']} |")
nphase = sum(len(f['clips']) for f in m['angriffe']); nanim = sum(1 for x in m['modelle'] if x['clip'])
tmpl = open(os.path.join(ROOT, 'Quelle', 'README.vorlage.md')).read()
out = (tmpl.replace('{MODTAB}', modtab).replace('{CT}', '\n'.join(ct)).replace('{FT}', '\n'.join(ft)).replace('{KITTRIS}', f"{m['kit']['dreiecke']:,}".replace(',', '.'))
       .replace('{NPHASE}', str(nphase)).replace('{NANIM}', str(nanim)))
open(os.path.join(ROOT, 'README.md'), 'w').write(out)
print('README.md', len(out))
